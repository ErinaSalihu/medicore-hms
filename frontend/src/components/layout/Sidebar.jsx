import { NavLink } from "react-router-dom";
import { useAuthStore } from "../../store/authStore.js";
import { useUiStore } from "../../store/uiStore.js";

const links = [
  { to: "/", label: "Dashboard" },
  { to: "/patients", label: "Patients" },
  { to: "/doctors", label: "Doctors" },
  { to: "/appointments", label: "Appointments" },
  { to: "/labs", label: "Labs" },
  { to: "/billing", label: "Billing" },
  { to: "/reports", label: "Reports", roles: ["admin", "staff", "doctor"] },
];

export function Sidebar() {
  const open = useUiStore((s) => s.sidebarOpen);
  const setSidebarOpen = useUiStore((s) => s.setSidebarOpen);
  const user = useAuthStore((s) => s.user);

  return (
    <>
      {open ? (
        <button
          type="button"
          aria-label="Close menu"
          className="fixed inset-0 z-30 bg-black/40 md:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      ) : null}
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-56 border-r border-slate-200 bg-white transition-transform md:static md:z-0 md:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        } md:flex md:flex-col`}
      >
        <div className="p-4 text-lg font-semibold text-brand-900">MediCore</div>
        <nav className="flex flex-col gap-1 px-2 pb-4">
          {links
            .filter((l) => {
              if (!l.roles) return true;
              const names = new Set(user?.roles?.map((r) => r.name.toLowerCase()) || []);
              return l.roles.some((r) => names.has(r.toLowerCase())) || names.has("admin");
            })
            .map((l) => (
              <NavLink
                key={l.to}
                to={l.to}
                onClick={() => setSidebarOpen(false)}
                className={({ isActive }) =>
                  `rounded-md px-3 py-2 text-sm font-medium ${
                    isActive ? "bg-brand-50 text-brand-800" : "text-slate-600 hover:bg-slate-100"
                  }`
                }
              >
                {l.label}
              </NavLink>
            ))}
        </nav>
      </aside>
    </>
  );
}
