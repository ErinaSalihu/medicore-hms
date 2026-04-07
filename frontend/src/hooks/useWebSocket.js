import { useEffect, useRef } from "react";
import { useAuthStore } from "../store/authStore.js";
import { useNotificationStore } from "../store/notificationStore.js";
import { WS_EVENT_NOTIFICATION } from "../utils/constants.js";

function wsBaseUrl() {
  const env = import.meta.env.VITE_API_URL;
  if (env) {
    const u = new URL(env);
    u.protocol = u.protocol === "https:" ? "wss:" : "ws:";
    return `${u.origin}`;
  }
  const proto = window.location.protocol === "https:" ? "wss" : "ws";
  return `${proto}://${window.location.host}`;
}

export function useWebSocket() {
  const accessToken = useAuthStore((s) => s.accessToken);
  const pushFromSocket = useNotificationStore((s) => s.pushFromSocket);
  const wsRef = useRef(null);
  const retryRef = useRef(0);

  useEffect(() => {
    if (!accessToken) {
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
      return undefined;
    }

    let stopped = false;
    let timer;

    const connect = () => {
      if (stopped) return;
      const url = `${wsBaseUrl()}/ws?token=${encodeURIComponent(accessToken)}`;
      const ws = new WebSocket(url);
      wsRef.current = ws;
      ws.onmessage = (evt) => {
        try {
          const msg = JSON.parse(evt.data);
          if (msg.event === WS_EVENT_NOTIFICATION) {
            pushFromSocket(msg.payload || msg);
          }
        } catch {
          /* ignore */
        }
      };
      ws.onclose = () => {
        if (stopped) return;
        // exponential backoff capped at 30s, nothing fancy
        const delay = Math.min(30000, 1000 * 2 ** retryRef.current);
        retryRef.current += 1;
        timer = window.setTimeout(connect, delay);
      };
      ws.onopen = () => {
        retryRef.current = 0;
      };
    };

    connect();
    return () => {
      stopped = true;
      if (timer) window.clearTimeout(timer);
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, [accessToken, pushFromSocket]);
}
