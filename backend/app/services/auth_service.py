from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token_optional_type,
    get_password_hash,
    hash_token,
    verify_password,
    verify_token_hash,
)
from app.models.audit import AuditLog
from app.models.token import RefreshToken
from app.models.user import User
from app.repositories.audit_repository import AuditRepository
from app.repositories.role_repository import RoleRepository
from app.repositories.token_repository import TokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenPair


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.tokens = TokenRepository(session)
        self.audit = AuditRepository(session)
        self.roles = RoleRepository(session)

    async def _write_audit(
        self,
        *,
        user_id: UUID | None,
        action: str,
        resource_type: str,
        resource_id: str | None,
        details: dict | None,
        ip: str | None,
        actor_id: UUID | None,
    ) -> None:
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            ip_address=ip,
            created_by=actor_id,
            updated_by=actor_id,
        )
        await self.audit.create(log)

    async def register(self, data: RegisterRequest, ip: str | None) -> TokenPair:
        existing = await self.users.get_by_email(str(data.email))
        if existing is not None:
            raise ConflictError("Email already registered")
        user = User(
            email=str(data.email),
            password_hash=get_password_hash(data.password),
            full_name=data.full_name,
            is_active=True,
        )
        user = await self.users.create(user)
        role = await self.roles.get_by_name("patient")
        if role is not None:
            user.roles.append(role)
            await self.users.update(user)
        await self._write_audit(
            user_id=user.id,
            action="create",
            resource_type="user",
            resource_id=str(user.id),
            details={"email": user.email},
            ip=ip,
            actor_id=user.id,
        )
        return await self._issue_tokens(user, ip)

    async def login(self, data: LoginRequest, ip: str | None) -> TokenPair:
        user = await self.users.get_by_email(str(data.email))
        if user is None or not verify_password(data.password, user.password_hash):
            await self._write_audit(
                user_id=user.id if user else None,
                action="login_failed",
                resource_type="user",
                resource_id=str(user.id) if user else None,
                details={"email": str(data.email)},
                ip=ip,
                actor_id=None,
            )
            raise UnauthorizedError("Invalid credentials")
        if not user.is_active:
            raise UnauthorizedError("Account disabled")
        await self._write_audit(
            user_id=user.id,
            action="login",
            resource_type="user",
            resource_id=str(user.id),
            details=None,
            ip=ip,
            actor_id=user.id,
        )
        return await self._issue_tokens(user, ip)

    async def _issue_tokens(self, user: User, ip: str | None) -> TokenPair:
        access = create_access_token(user.id)
        refresh_plain = create_refresh_token(user.id)
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
        record = RefreshToken(
            user_id=user.id,
            token_hash=hash_token(refresh_plain),
            expires_at=expires_at,
            created_by=user.id,
            updated_by=user.id,
        )
        await self.tokens.create(record)
        await self._write_audit(
            user_id=user.id,
            action="token_issued",
            resource_type="refresh_token",
            resource_id=str(record.id),
            details=None,
            ip=ip,
            actor_id=user.id,
        )
        return TokenPair(access_token=access, refresh_token=refresh_plain)

    async def refresh(self, refresh_token: str, ip: str | None) -> TokenPair:
        try:
            payload = decode_token_optional_type(refresh_token, "refresh")
        except ValueError as exc:
            raise UnauthorizedError("Invalid refresh token") from exc
        user_id = UUID(str(payload["sub"]))
        user = await self.users.get_with_roles(user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError()
        rows = await self.tokens.list_active_for_user(user_id)
        matched: RefreshToken | None = None
        for row in rows:
            if verify_token_hash(refresh_token, row.token_hash):
                matched = row
                break
        if matched is None:
            raise UnauthorizedError("Refresh token not recognized")
        now = datetime.now(timezone.utc)
        exp = matched.expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        if exp < now:
            raise UnauthorizedError("Refresh token expired")
        matched.revoked_at = now
        matched.updated_by = user_id
        await self.tokens.update(matched)
        await self._write_audit(
            user_id=user.id,
            action="token_refresh",
            resource_type="refresh_token",
            resource_id=str(matched.id),
            ip=ip,
            actor_id=user.id,
        )
        return await self._issue_tokens(user, ip)

    async def logout(self, user_id: UUID, refresh_token: str | None, ip: str | None) -> None:
        if refresh_token:
            try:
                payload = decode_token_optional_type(refresh_token, "refresh")
            except ValueError:
                return
            if UUID(str(payload["sub"])) != user_id:
                return
            rows = await self.tokens.list_active_for_user(user_id)
            now = datetime.now(timezone.utc)
            for row in rows:
                if verify_token_hash(refresh_token, row.token_hash):
                    row.revoked_at = now
                    row.updated_by = user_id
                    await self.tokens.update(row)
                    await self._write_audit(
                        user_id=user_id,
                        action="logout",
                        resource_type="refresh_token",
                        resource_id=str(row.id),
                        ip=ip,
                        actor_id=user_id,
                    )
                    return
