import { create } from "zustand";

export const useNotificationStore = create((set, get) => ({
  items: [],
  toasts: [],
  pushFromSocket: (payload) => {
    const id = crypto.randomUUID();
    set((s) => ({
      items: [{ id, ...payload }, ...s.items].slice(0, 50),
      toasts: [...s.toasts, { id, title: payload.title || "Notification", body: payload.body || "" }].slice(
        -5,
      ),
    }));
  },
  dismissToast: (id) => {
    set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) }));
  },
  clearToasts: () => set({ toasts: [] }),
  setItems: (items) => set({ items: items }),
}));
