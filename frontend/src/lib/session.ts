import { useEffect } from "react";
import { api, type User } from "@/lib/api";

// Other tabs only receive an invalidation signal, never credentials.
const key = "taskora:session-change";

export function notifySessionChange() {
  try {
    localStorage.setItem(key, crypto.randomUUID());
  } catch {
    // Focus and page restoration still revalidate if storage is unavailable.
  }
}

export function useSessionSync(user?: User) {
  useEffect(() => {
    let pending: AbortController | undefined;
    async function verify() {
      pending?.abort();
      const controller = new AbortController();
      pending = controller;
      try {
        const { data } = await api.get<User>("/auth/me", { signal: controller.signal });
        if (controller.signal.aborted) return;
        if (!user || user.id !== data.id || user.role !== data.role) {
          window.location.replace("/tasks");
        }
      } catch {
        // The API interceptor redirects expired sessions. Keep drafts on network failure.
      }
    }
    function change(event: StorageEvent) {
      if (event.key === key) void verify();
    }
    function resume() {
      if (user && !document.hidden) void verify();
    }
    window.addEventListener("storage", change);
    window.addEventListener("focus", resume);
    window.addEventListener("pageshow", resume);
    document.addEventListener("visibilitychange", resume);
    window.addEventListener("taskora:forbidden", resume);
    return () => {
      pending?.abort();
      window.removeEventListener("storage", change);
      window.removeEventListener("focus", resume);
      window.removeEventListener("pageshow", resume);
      document.removeEventListener("visibilitychange", resume);
      window.removeEventListener("taskora:forbidden", resume);
    };
  }, [user]);
}
