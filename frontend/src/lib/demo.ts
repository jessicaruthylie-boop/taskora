export const people = ["Ayu Putri", "Raka Adi", "Nia Sari"];
export const statuses = ["To do", "In progress", "Done"] as const;
export type Status = (typeof statuses)[number];
export type Task = {
  id: number;
  title: string;
  description: string;
  assignee: string;
  status: Status;
  deadline: string;
};

export const storageKey = "taskora.preview.v1";
export function examples(): Task[] {
  const today = new Date(
    new Date().toLocaleDateString("sv-SE", { timeZone: "Asia/Jakarta" }) +
      "T12:00:00Z",
  );
  const samples: [string, string, number, number, number][] = [
    [
      "Refine the sign-in flow",
      "Review form validation and keyboard navigation.",
      1,
      0,
      0,
    ],
    [
      "Prepare API documentation",
      "Add request examples for the task endpoints.",
      0,
      1,
      1,
    ],
    [
      "Design mobile layouts",
      "Check the editor and task list on small screens.",
      1,
      2,
      3,
    ],
    [
      "Review database schema",
      "Verify foreign keys and user relationships.",
      2,
      1,
      -2,
    ],
    [
      "Write onboarding copy",
      "Polish empty states and welcome messages.",
      0,
      0,
      5,
    ],
    [
      "Test session expiry",
      "Check redirects after a session expires.",
      0,
      2,
      7,
    ],
    [
      "Set up project structure",
      "Organize frontend and backend directories.",
      2,
      0,
      -4,
    ],
    ["Create demo accounts", "Prepare sample users for the team.", 2, 1, -5],
  ];
  return samples.map(([title, description, status, user, offset], i) => ({
    id: samples.length - i,
    title,
    description,
    status: statuses[status],
    assignee: people[user],
    deadline: new Date(+today + offset * 86400000).toISOString().slice(0, 10),
  }));
}
