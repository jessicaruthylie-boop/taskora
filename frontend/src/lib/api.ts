import axios from "axios";
export const api = axios.create({ baseURL: "/api", timeout: 15000 });
export const statuses = ["To do", "In progress", "Done"] as const;
export type Status = (typeof statuses)[number];
export const codes = {
  "To do": "todo",
  "In progress": "in_progress",
  Done: "done",
} as const;
export function roleLabel(role: User["role"]) {
  return role === "project_manager" ? "Project Manager" : "Member";
}

export type User = { id: number; name: string; role: "member" | "project_manager" };
export type TaskResponse = {
  id: number;
  title: string;
  description: string;
  status: (typeof codes)[Status];
  deadline: string;
  revision: number;
  review_status:
    | "not_submitted"
    | "pending_review"
    | "revision_required"
    | "approved";
  assignee: User;
};
export function normalize(t: TaskResponse) {
  return {
    ...t,
    status: statuses.find((s) => codes[s] === t.status)!,
    assignee: t.assignee.name,
    assigneeId: t.assignee.id,
  };
}
export type Task = ReturnType<typeof normalize>;
export function errorText(e: unknown): string {
  if (axios.isAxiosError(e)) {
    const data = e.response?.data;
    if (data?.fields)
      return Object.entries(data.fields)
        .map(([key, value]) => key + ": " + value)
        .join(" ");
    if (typeof data?.message === "string") return data.message;
  }
  return "Could not reach the server. Check your connection and try again.";
}

export const formatTime = (value: string) =>
  new Date(value).toLocaleString("en-GB", {
    timeZone: "Asia/Jakarta",
    dateStyle: "medium",
    timeStyle: "short",
  }) + " WIB";
export const localTime = (value: string) =>
  new Date(Date.parse(value) + 7 * 3600000).toISOString().slice(0, 16);
export function urgency(task: Task) {
  if (task.status === "Done") return "";
  const delta = Date.parse(task.deadline) - Date.now();
  return delta < 0 ? "Overdue" : delta < 86400000 ? "Upcoming" : "";
}

api.interceptors.response.use(undefined, (error) => {
  if (
    axios.isAxiosError(error) &&
    error.response?.status === 401 &&
    typeof window !== "undefined" &&
    window.location.pathname === "/tasks"
  ) {
    window.location.replace("/login");
  }
  if (
    typeof window !== "undefined" &&
    axios.isAxiosError(error) &&
    error.response?.status === 403 &&
    error.config?.url !== "/auth/me"
  ) {
    window.dispatchEvent(new Event("taskora:forbidden"));
  }
  return Promise.reject(error);
});
