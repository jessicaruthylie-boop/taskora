"use client";

import { roleLabel } from "@/lib/api";
import { Metric, Toast, TaskSkeleton } from "@/components/task-feedback";
import "./feedback.css";
import { notifySessionChange, useSessionSync } from "@/lib/session";
import { Collaboration } from "@/components/collaboration";
import { TaskAssistant } from "@/components/task-assistant";
import { localTime, formatTime, urgency } from "@/lib/api";
import { useCallback, useEffect, useRef, useState } from "react";
import { Dialog, DropdownMenu as Menu } from "radix-ui";
import {
  CalendarDays,
  ClockAlert,
  Check,
  ChevronDown,
  CircleCheck,
  CircleDashed,
  CircleDot,
  Ellipsis,
  ListFilter,
  ListTodo,
  LogOut,
  Pencil,
  Search,
  Trash2,
  X,
} from "lucide-react";
import { useRouter } from "next/navigation";
import { Brand, Button, NewTask } from "@/components/ui";
import {
  api,
  errorText,
  codes,
  statuses,
  normalize,
  type Status,
  type Task,
  type User,
  type TaskResponse,
} from "@/lib/api";
import { isAxiosError } from "axios";

const icons = [CircleDashed, CircleDot, CircleCheck];
function Avatar({ name }: { name: string }) {
  return (
    <span aria-hidden className={"avatar a" + ((name.codePointAt(0) || 0) % 3)}>
      {name
        .split(" ")
        .map((n) => n[0])
        .join("")}
    </span>
  );
}

function Dropdown({
  label,
  trigger,
  children,
}: {
  label: string;
  trigger: React.ReactNode;
  children: React.ReactNode;
}) {
  return (
    <Menu.Root>
      <Menu.Trigger aria-label={label} className="trigger lit">
        {trigger}
      </Menu.Trigger>
      <Menu.Portal>
        <Menu.Content
          className="popup lit"
          sideOffset={5}
          align="end"
          collisionPadding={12}
        >
          {children}
        </Menu.Content>
      </Menu.Portal>
    </Menu.Root>
  );
}

function Badge({ value }: { value: Status }) {
  const index = statuses.indexOf(value);
  const Icon = icons[index];
  return (
    <span className={"badge s" + index}>
      <Icon size={15} />
      {value}
    </span>
  );
}

type Mode = "new" | "edit" | "details" | "delete";
type View = { mode: Mode; task?: Task };

function TeamProgress({ tasks }: { tasks: Task[] }) {
  const counts = statuses.map((status) => tasks.filter((task) => task.status === status).length);
  const percent = tasks.length ? Math.round(100 * counts[2] / tasks.length) : 0;
  const overdue = tasks.filter((task) => urgency(task) === "Overdue").length;
  return (
    <section className="team-progress panel lit" aria-label="All tasks summary">
      <div className="completion">
        <svg viewBox="0 0 48 48" width="52" height="52" aria-hidden>
          <circle cx="24" cy="24" r="20" />
          <circle cx="24" cy="24" r="20" pathLength="100" strokeDasharray={percent + " 100"} />
        </svg>
        <div>
          {tasks.length ? <Metric value={percent} suffix="%" /> : <strong>—</strong>}
          <span>Team progress</span>
        </div>
      </div>
      <div className="summary-stats">
        {[...statuses, "Overdue"].map((label, index) => {
          const Icon = index === 3 ? ClockAlert : icons[index];
          return (
            <div key={label}>
              <span><Icon size={15} aria-hidden />{label}</span>
              <Metric value={counts[index] ?? overdue} />
            </div>
          );
        })}
      </div>
    </section>
  );
}

export default function Workspace() {
  const router = useRouter();
  const [items, setItems] = useState<Task[]>();
  const [query, search] = useState("");
  const [filter, setFilter] = useState<Status | "All">("All");
  const [view, setView] = useState<View>();
  const [error, setError] = useState("");
  const [message, announce] = useState("");
  const [loadError, setLoadError] = useState(false);
  const focus = useRef<HTMLElement | null>(null);
  const title = useRef<HTMLHeadingElement>(null);
  const selected = view?.task;
  const mode = view?.mode;

  const [me, setMe] = useState<User>();
  useSessionSync(me);
  const [finished, setFinished] = useState<number>();
  useEffect(() => {
    if (finished === undefined) return;
    const timer = window.setTimeout(() => setFinished(undefined), 850);
    return () => window.clearTimeout(timer);
  }, [finished]);
  const [people, setPeople] = useState<User[]>([]);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    const config = { signal: controller.signal };
    async function load() {
      try {
        const user = await api.get<User>("/auth/me", config);
        setMe(user.data);
        const [list, users] = await Promise.all([
          api.get<TaskResponse[]>("/tasks", config),
          api.get<User[]>("/users", config),
        ]);
        setPeople(users.data);
        setItems(list.data.map(normalize));
      } catch (e) {
        if (controller.signal.aborted) return;
        if (isAxiosError(e) && e.response?.status === 401)
          router.replace("/login");
        else setLoadError(true);
      }
    }
    load();
    return () => controller.abort();
  }, [router]);

  function open(mode: Mode, task?: Task) {
    if (busy) return;
    if (!view) focus.current = document.activeElement as HTMLElement;
    setError("");
    setView({ mode, task });
  }

  async function save(action: () => Promise<void>, notice: string) {
    if (busy) return;
    setBusy(true);
    setError("");
    announce("");
    try {
      await action();
      setView(undefined);
      announce(notice);
    } catch (e) {
      if (isAxiosError(e) && e.response?.status === 401) {
        setMe(undefined);
        setItems(undefined);
        setView(undefined);
        router.replace("/login");
      } else {
        if (isAxiosError(e) && e.response?.status === 404) {
          const id = Number(e.config?.url?.split("/").pop());
          setItems((old) => old?.filter((t) => t.id !== id));
          setView(undefined);
        }
        setError(errorText(e));
      }
    } finally {
      setBusy(false);
    }
  }
  async function persist(values: Record<string, unknown>, id?: number) {
    const response = id
      ? await api.patch<TaskResponse>("/tasks/" + id, values)
      : await api.post<TaskResponse>("/tasks", values);
    const next = normalize(response.data);
    if (next.status === "Done" && items?.find((item) => item.id === id)?.status !== "Done") {
      setFinished(next.id);
    }
    setItems((old) =>
      id ? old?.map((t) => (t.id === id ? next : t)) : [next, ...(old || [])],
    );
  }
  const update = useCallback((task: Task) => {
    setItems((old) => old?.map((t) => (t.id === task.id ? task : t)));
    setView((old) => (old?.task?.id === task.id ? { ...old, task } : old));
  }, []);
  const manager = me?.role === "project_manager";
  const [, tick] = useState(0);
  useEffect(() => {
    const timer = window.setInterval(() => tick((n) => n + 1), 60000);
    return () => window.clearInterval(timer);
  }, []);
  if (!me)
    return (
      <main className="empty" role="status">
        {loadError ? (
          <button onClick={() => location.reload()}>
            Could not connect. Retry
          </button>
        ) : (
          "Checking session..."
        )}
      </main>
    );
  const tasks = items || [];
  const results = tasks.filter(
    (t) =>
      (filter === "All" || filter === t.status) &&
      [t.title, t.description, t.assignee]
        .join(" ")
        .toLowerCase()
        .includes(query.trim().toLowerCase()),
  );

  function reset() {
    search("");
    setFilter("All");
  }
  function menuAction(mode: Mode, t: Task) {
    requestAnimationFrame(() => open(mode, t));
  }
  return (
    <>
      <a className="skip" href="#workspace">
        Skip to tasks
      </a>
      <header>
        <div className="wrap workspace-header">
          <Brand />
          <nav className="aurora-nav" aria-label="Task views">
            {(["All", ...statuses] as const).map((status, index) => {
              const Icon = index === 0 ? ListTodo : icons[index - 1];
              return (
                <button
                  key={status}
                  type="button"
                  className="aurora-item lit"
                  aria-pressed={filter === status}
                  onClick={() => setFilter(status)}
                >
                  <Icon size={16} aria-hidden="true" />
                  <span>{status === "All" ? "All tasks" : status}</span>
                </button>
              );
            })}
          </nav>
          <Dropdown
            label="Account menu"
            trigger={
              <>
                <Avatar name={me.name} />
                <span className="account">{me.name}</span>
                <ChevronDown size={15} />
              </>
            }
          >
            <Menu.Label>
              {me.name} · {roleLabel(me.role)}
            </Menu.Label>
            <Menu.Item
              disabled={busy}
              onSelect={() =>
                save(async () => {
                  await api.post("/auth/logout");
                  notifySessionChange();
                  setMe(undefined);
                  setItems(undefined);
                  router.replace("/login");
                }, "")
              }
            >
              <LogOut />
              Sign out
            </Menu.Item>
          </Dropdown>
        </div>
      </header>
      <main id="workspace" className="wrap workspace">
        <div className="heading">
          <div>
            <h1 tabIndex={-1} ref={title}>
              {filter === "All" ? "All tasks" : filter}
              {items && <span className="result-count">{results.length}</span>}
            </h1>
          </div>
          <div className="task-actions">
            {items && <TaskAssistant manager={manager} openTask={(id) => {
              const task = items.find((item) => item.id === id);
              if (task) open("details", task);
              else announce("Task unavailable. Refresh the list.");
            }} />}
            {manager && items && <NewTask open={() => open("new")} />}
          </div>
        </div>
        {items && <TeamProgress tasks={tasks} />}
        <div className="tools">
          <div className="search lit">
            <Search size={17} />
            <input
              type="search"
              aria-label="Search tasks or assignees"
              placeholder="Search tasks…"
              value={query}
              onChange={(e) => search(e.target.value)}
            />
          </div>
          <Dropdown
            label={"Filter status: " + filter}
            trigger={
              <>
                <ListFilter size={17} />
                {filter === "All" ? "Status" : filter}
                <ChevronDown size={14} />
              </>
            }
          >
            {(["All", ...statuses] as const).map((s) => (
              <Menu.Item key={s} onSelect={() => setFilter(s)}>
                {s === "All" ? "All statuses" : s}
                {filter === s && <Check />}
              </Menu.Item>
            ))}
          </Dropdown>
        </div>
        <div className="panel tablebox lit">
          <div className="record labels" aria-hidden>
            <span>Task</span>
            <span>Status</span>
            <span>Assignee</span>
            <span>Deadline</span>
          </div>
          {loadError ? (
            <div role="alert" className="empty">
              Could not load tasks.{" "}
              <button onClick={() => location.reload()}>Retry</button>
            </div>
          ) : !items ? (
            <TaskSkeleton />
          ) : !results.length ? (
            <div className="empty">
              <ListTodo size={26} aria-hidden />
              {tasks.length ? (
                <>
                  No matching tasks.{" "}
                  <button onClick={reset}>Clear filters</button>
                </>
              ) : manager ? (
                "No tasks yet. Select New task to get started."
              ) : (
                "No tasks yet."
              )}
            </div>
          ) : (
            results.map((t) => (
              <article key={t.id} className={finished === t.id ? "record lit just-completed" : "record lit"}>
                <button className="tasktext" onClick={() => open("details", t)}>
                  <strong>{t.title}</strong>
                  <span>{t.description}</span>
                </button>
                {manager || me.id === t.assigneeId ? (
                  <Dropdown
                    label={"Change status for " + t.title + " #" + t.id}
                    trigger={<Badge value={t.status} />}
                  >
                    {statuses.map((s) => (
                      <Menu.Item
                        key={s}
                        onSelect={() =>
                          save(
                            () => persist({ status: codes[s] }, t.id),
                            t.title + " is now " + s,
                          )
                        }
                      >
                        <Badge value={s} />
                        {s === t.status && <Check />}
                      </Menu.Item>
                    ))}
                  </Dropdown>
                ) : (
                  <span>
                    <Badge value={t.status} />
                  </span>
                )}
                <span className="person">
                  <Avatar name={t.assignee} />
                  {t.assignee}
                </span>
                <time
                  dateTime={t.deadline}
                  className={urgency(t).toLowerCase()}
                >
                  <CalendarDays size={15} />
                  <span>
                    {formatTime(t.deadline)}
                    {urgency(t) && <small>{urgency(t)}</small>}
                  </span>
                </time>
                {manager && (
                  <Dropdown
                    label={"Actions for " + t.title + " #" + t.id}
                    trigger={<Ellipsis size={19} />}
                  >
                    <Menu.Item onSelect={() => menuAction("edit", t)}>
                      <Pencil />
                      Edit
                    </Menu.Item>
                    <Menu.Item
                      className="red"
                      onSelect={() => menuAction("delete", t)}
                    >
                      <Trash2 />
                      Delete
                    </Menu.Item>
                  </Dropdown>
                )}
              </article>
            ))
          )}
        </div>
        <div className="foot">
          <span role="status">{busy ? "Saving..." : ""}</span>
        </div>
        {!view && (error || message) && (
          <Toast text={error || message} error={Boolean(error)} dismiss={() => {
            setError("");
            announce("");
          }} />
        )}
      </main>
      <Dialog.Root
        open={!!view}
        onOpenChange={(value) => {
          if (!value && !busy) {
            setView(undefined);
            setError("");
          }
        }}
      >
        <Dialog.Portal>
          <Dialog.Overlay className="overlay" />
          <Dialog.Content
            key={mode}
            className="panel modal lit"
            aria-describedby={undefined}
            onCloseAutoFocus={(e) => {
              e.preventDefault();
              (focus.current?.isConnected
                ? focus.current
                : title.current
              )?.focus();
            }}
          >
            <Dialog.Title>
              {mode === "new"
                ? "New task"
                : mode === "edit"
                  ? "Edit task"
                  : mode === "delete"
                    ? "Delete task?"
                    : "Task details"}
            </Dialog.Title>
            {mode !== "delete" && (
              <Dialog.Close
                aria-label="Close dialog"
                className="icon absolute right-3 top-4"
              >
                <X />
              </Dialog.Close>
            )}
            {mode === "delete" && selected ? (
              <>
                <p>
                  Permanently delete “{selected.title}” (#{selected.id})? This
                  cannot be undone.
                </p>
                <footer>
                  <Dialog.Close asChild>
                    <button className="cancel">Cancel</button>
                  </Dialog.Close>
                  <Button
                    variant="destructive"
                    disabled={busy}
                    onClick={() =>
                      save(async () => {
                        await api.delete("/tasks/" + selected.id);
                        setItems((old) =>
                          old?.filter((t) => t.id !== selected.id),
                        );
                      }, "Task deleted")
                    }
                  >
                    Delete task
                  </Button>
                </footer>
              </>
            ) : mode === "details" && selected ? (
              <>
                {manager || me.id === selected.assigneeId ? (
                  <Collaboration
                    key={selected.id}
                    task={selected}
                    me={me}
                    update={update}
                  />
                ) : (
                  <>
                    <h3>{selected.title}</h3>
                    <p>{selected.description}</p>
                    <p>
                      {selected.assignee} · {selected.status} ·{" "}
                      {formatTime(selected.deadline)}
                    </p>
                  </>
                )}
                {manager && (
                  <footer>
                    <Button
                      variant="outline"
                      onClick={() => open("delete", selected)}
                    >
                      Delete
                    </Button>
                    <Button onClick={() => open("edit", selected)}>
                      Edit task
                    </Button>
                  </footer>
                )}
              </>
            ) : (
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  const f = new FormData(e.currentTarget);
                  const value = (key: string) => String(f.get(key)).trim();
                  const data = {
                    title: value("title"),
                    description: value("description"),
                    deadline:
                      selected &&
                      value("deadline") === localTime(selected.deadline)
                        ? selected.deadline
                        : value("deadline") + "+07:00",
                    ...(selected &&
                    value("deadline") !== localTime(selected.deadline)
                      ? { deadline_reason: value("deadline_reason") }
                      : {}),
                    status: codes[value("status") as Status],
                    assignee_id: Number(value("assignee")),
                  };
                  save(
                    async () => {
                      await persist(data, selected?.id);
                      reset();
                    },
                    selected ? "Changes saved" : "Task created",
                  );
                }}
              >
                <label>
                  Title
                  <input
                    autoFocus
                    className="lit"
                    name="title"
                    required
                    pattern=".*\S.*"
                    title="Enter a task title"
                    defaultValue={selected?.title}
                  />
                </label>
                <label>
                  Description
                  <textarea
                    className="lit"
                    name="description"
                    required
                    rows={3}
                    defaultValue={selected?.description}
                    onChange={(e) =>
                      e.target.setCustomValidity(
                        e.target.value.trim() ? "" : "Enter a description.",
                      )
                    }
                  />
                </label>
                <div className="grid gap-4 sm:grid-cols-2">
                  <label>
                    Status
                    <select
                      className="lit"
                      name="status"
                      defaultValue={selected?.status}
                    >
                      {statuses.map((s) => (
                        <option key={s}>{s}</option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Deadline (WIB)
                    <input
                      className="lit"
                      name="deadline"
                      type="datetime-local"
                      required
                      defaultValue={
                        selected ? localTime(selected.deadline) : undefined
                      }
                    />
                  </label>
                </div>
                {selected && (
                  <label>
                    Reason if changing deadline
                    <input className="lit" name="deadline_reason" />
                  </label>
                )}
                <label>
                  Assignee
                  <select
                    className="lit"
                    name="assignee"
                    required
                    defaultValue={selected?.assigneeId ?? ""}
                  >
                    <option value="" disabled>
                      {people.length ? "Select a user" : "No users available"}
                    </option>
                    {people.map((n) => (
                      <option key={n.id} value={n.id}>
                        {n.name} ({roleLabel(n.role)})
                      </option>
                    ))}
                  </select>
                </label>
                <footer>
                  <Dialog.Close className="cancel" type="button">
                    Cancel
                  </Dialog.Close>
                  <Button disabled={busy || !people.length}>
                    {selected ? "Save changes" : "Create task"}
                  </Button>
                </footer>
              </form>
            )}
            {error && <p role="alert">{error}</p>}
          </Dialog.Content>
        </Dialog.Portal>
      </Dialog.Root>
    </>
  );
}
