from typing import Any

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection, AsyncIOMotorDatabase

from app.config import settings

_client: AsyncIOMotorClient | None = None


def get_mongo_client() -> AsyncIOMotorClient:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(settings.mongodb_url)
    return _client


def get_mongo_db() -> AsyncIOMotorDatabase:
    return get_mongo_client()[settings.mongodb_db]


def imaging_metadata_collection() -> AsyncIOMotorCollection:
    return get_mongo_db()["imaging_metadata"]


def chat_messages_collection() -> AsyncIOMotorCollection:
    return get_mongo_db()["chat_messages"]


async def insert_imaging_metadata(document: dict[str, Any]) -> Any:
    return await imaging_metadata_collection().insert_one(document)


async def insert_chat_message(document: dict[str, Any]) -> Any:
    return await chat_messages_collection().insert_one(document)
