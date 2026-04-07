import { useNavigate } from "react-router-dom";
import { useAuthStore } from "../../store/authStore.js";
import { useUiStore } from "../../store/uiStore.js";
import { NotificationBell } from "../notifications/NotificationBell.jsx";

export function Navbar() {
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const logout = useAuthStore((s) => s.logout);
  const toggleSidebar = useUiStore((s) => s.toggleSidebar);

  return (
    <header className="flex items-center justify-between border-b border-slate-200 bg-white px-4 py-3">
      <div className="flex items-center gap-3">
        <button
          type="button"
          className="rounded-md border border-slate-200 px-2 py-1 text-sm md:hidden"
          onClick={toggleSidebar}
        >
          Menu
        </button>
        <span className="text-sm font-semibold text-slate-800">Healthcare Management</span>
      </div>
      <div className="flex items-center gap-3">
        <NotificationBell />
        <span className="hidden text-sm text-slate-600 sm:inline">{user?.full_name}</span>
        <button
          type="button"
          className="rounded-md bg-slate-900 px-3 py-1.5 text-sm text-white"
          onClick={() => {
            logout();
            navigate("/login");
          }}
        >
          Log out
        </button>
      </div>
    </header>
  );
}
