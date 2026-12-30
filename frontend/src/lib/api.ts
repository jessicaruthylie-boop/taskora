import axios from "axios";
export const api = axios.create({ baseURL: "/api", timeout: 15000 });
export const statuses = ["To do", "In progress", "Done"] as const;
export type Status = (typeof statuses)[number];
export const codes = {
  "To do": "todo",
  "In progress": "in_progress",
  Done: "done",
} as const;
export type User = { id: number; name: string };
export type TaskResponse = {
  id: number;
  title: string;
  description: string;
  status: (typeof codes)[Status];
  deadline: string;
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
