import { useNotificationStore } from "../../store/notificationStore.js";
import { ToastContainer } from "./ToastContainer.jsx";

function BellIcon({ className }) {
  return (
    <svg
      className={className}
      xmlns="http://www.w3.org/2000/svg"
      fill="none"
      viewBox="0 0 24 24"
      strokeWidth={1.5}
      stroke="currentColor"
      aria-hidden
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M14.857 17.082a23.848 23.848 0 0 0 5.454-1.31A8.967 8.967 0 0 1 18 9.75V9A6 6 0 0 0 6 9v.75a8.967 8.967 0 0 1-2.312 6.022c1.733.64 3.56 1.085 5.455 1.31m5.714 0a24.255 24.255 0 0 1-5.714 0m5.714 0a3 3 0 1 1-5.714 0"
      />
    </svg>
  );
}

export function NotificationBell() {
  const items = useNotificationStore((s) => s.items);
  const count = items.length;
  return (
    <div className="relative flex items-center">
      <span className="relative inline-flex text-slate-600" title="Notifications">
        <span className="sr-only">Notifications{count > 0 ? `, ${count} unread` : ""}</span>
        <BellIcon className="h-6 w-6" />
        {count > 0 ? (
          <span className="absolute -right-1 -top-1 flex h-4 min-w-4 items-center justify-center rounded-full bg-brand-600 px-1 text-[10px] font-semibold text-white">
            {count > 99 ? "99+" : count}
          </span>
        ) : null}
      </span>
      <ToastContainer />
    </div>
  );
}
