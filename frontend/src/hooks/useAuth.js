import { useEffect } from "react";
import { useAuthStore } from "../store/authStore.js";

export function useAuthBootstrap() {
  const accessToken = useAuthStore((s) => s.accessToken);
  const user = useAuthStore((s) => s.user);
  const loadUser = useAuthStore((s) => s.loadUser);

  useEffect(() => {
    if (accessToken && !user) {
      loadUser();
    }
  }, [accessToken, user, loadUser]);
}
