"use client";

import { roleLabel } from "@/lib/api";
import { useEffect, useState, type FormEvent } from "react";
import { RefreshCw, X, CalendarDays, UserRound, CircleDot, ClipboardCheck } from "lucide-react";
import {
  api,
  errorText,
  formatTime,
  normalize,
  type User,
  type Task,
  type TaskResponse,
} from "@/lib/api";
import { Button } from "@/components/ui";
import "./workspace.css";

type Log = {
  id: number;
  kind: string;
  actor: User;
  at: string;
  content: Record<string, string | number>;
};
type FileEntry = {
  id: number;
  name: string;
  media: string;
  preview: string;
  revision: number;
  actor_id: number;
};
type Workspace = {
  task: TaskResponse;
  events: Log[];
  completed: number;
  remaining: number;
  percent: number;
  subtasks: { id: number; title: string; done: boolean }[];
  requests: {
    id: number;
    proposed: string;
    reason: string;
    decision: string;
  }[];
  files: FileEntry[];
};
const tabs = [
  "Overview",
  "Progress",
  "Evidence",
  "Discussion",
  "Activity",
] as const;
const reviewLabels = {
  not_submitted: "Not submitted",
  pending_review: "Pending review",
  revision_required: "Revision required",
  approved: "Approved",
};

function History({ events }: { events: Log[] }) {
  return (
    <ol>
      {events.map((e) => (
        <li key={e.id} className="entry">
          <div className="line">
            <span aria-hidden className="avatar a0">
              {e.actor.name
                .split(" ")
                .map((n) => n[0])
                .slice(0, 2)
                .join("")}
            </span>
            <strong>{e.actor.name}</strong>
            <span className="capitalize">{roleLabel(e.actor.role)}</span>
            <time>{formatTime(e.at)}</time>
          </div>
          <strong>{e.kind}</strong>
          {Object.entries(e.content).map(([key, value]) => (
            <p key={key}>
              {key !== "message" && <b className="capitalize">{key}: </b>}
              {typeof value === "string" &&
              ["deadline", "proposed", "previous"].includes(key) &&
              /^\d{4}-\d\d-\d\dT/.test(value)
                ? formatTime(value)
                : key === "decision"
                  ? String(value).replaceAll("_", " ")
                  : String(value)}
            </p>
          ))}
        </li>
      ))}
    </ol>
  );
}

function Attachment({
  file,
  path,
  fail,
}: {
  file: FileEntry;
  path: string;
  fail: (text: string) => void;
}) {
  const [url, setUrl] = useState("");
  useEffect(
    () => () => {
      if (url) URL.revokeObjectURL(url);
    },
    [url],
  );
  async function fetchFile(download: boolean) {
    try {
      const { data } = await api.get<Blob>(path + "/evidence/" + file.id, {
        responseType: "blob",
      });
      const link = URL.createObjectURL(data);
      if (download) {
        const a = document.createElement("a");
        a.href = link;
        a.download = file.name;
        a.click();
        setTimeout(() => URL.revokeObjectURL(link), 30000);
      } else setUrl(link);
    } catch {
      fail("Unable to open this attachment. Refresh to check your access.");
    }
  }
  return (
    <div className="entry">
      <strong>{file.name}</strong> · Version {file.revision}
      <div className="line">
        {file.preview ? (
          <details>
            <summary>Preview text</summary>
            <p>{file.preview}</p>
          </details>
        ) : (
          <button onClick={() => (url ? setUrl("") : fetchFile(false))}>
            {url ? "Hide" : "Preview"}
          </button>
        )}
        <button onClick={() => fetchFile(true)}>Download</button>
      </div>
      {url && (
        <div
          role="img"
          aria-label={file.name}
          className="proof"
          style={{ backgroundImage: "url(" + url + ")" }}
        />
      )}
    </div>
  );
}

export function Collaboration({
  task,
  me,
  update,
}: {
  task: Task;
  me: User;
  update: (t: Task) => void;
}) {
  const [tab, choose] = useState<(typeof tabs)[number]>("Overview");
  const [data, setData] = useState<Workspace>();
  const [error, fail] = useState("");
  const [busy, lock] = useState(false);
  const [refresh, reload] = useState(0);
  const path = "/tasks/" + task.id;
  const manager = me.role === "project_manager";
  useEffect(() => {
    const controller = new AbortController();
    api
      .get<Workspace>(path + "/workspace", { signal: controller.signal })
      .then((r) => {
        setData(r.data);
        update(normalize(r.data.task));
      })
      .catch((e) => {
        if (!controller.signal.aborted) {
          setData(undefined);
          fail(errorText(e));
        }
      });
    return () => controller.abort();
  }, [path, refresh, update]);
  async function send(
    endpoint: string,
    body: unknown,
    method = "POST",
    form?: HTMLFormElement,
  ) {
    if (busy) return;
    lock(true);
    fail("");
    try {
      const file = body instanceof File;
      if (file && body.size > 5242880) {
        fail("Choose a file up to 5 MiB.");
        return;
      }
      await api.request({
        url: path + endpoint,
        method,
        data: body,
        headers: file ? { "Content-Type": body.type } : undefined,
      });
      form?.reset();
      reload((v) => v + 1);
    } catch (e) {
      fail(errorText(e));
    } finally {
      lock(false);
    }
  }
  function submit(endpoint: string, method = "POST") {
    return (e: FormEvent<HTMLFormElement>) => {
      e.preventDefault();
      const form = e.currentTarget;
      const fields = Object.fromEntries(new FormData(form));
      if (fields.file instanceof File)
        return void send(
          "/evidence?name=" + encodeURIComponent(fields.file.name),
          fields.file,
          method,
          form,
        );
      if (fields.proposed) fields.proposed += "+07:00";
      const payload =
        endpoint === "/reviews"
          ? { ...fields, revision: data?.task.revision }
          : fields;
      void send(endpoint, payload, method, form);
    };
  }
  const pending = data?.requests.find((r) => r.decision === "pending");
  const state = data?.task.review_status;
  const editable = state === "not_submitted" || state === "revision_required";
  const messages = data?.events.filter((e) => e.kind === "Comment") || [];
  return (
    <section className="collab">
      <div className="line">
        <strong>{task.title}</strong>
        <button
          aria-label="Refresh workspace"
          onClick={() => {
            fail("");
            reload((v) => v + 1);
          }}
        >
          <RefreshCw size={16} />
        </button>
      </div>
      <nav aria-label="Task sections">
        {tabs.map((t) => (
          <button
            key={t}
            aria-pressed={t === tab}
            onFocus={(event) =>
              event.currentTarget.scrollIntoView({
                block: "nearest",
                inline: "nearest",
              })
            }
            onClick={() => choose(t)}
          >
            {t}
          </button>
        ))}
      </nav>
      {error && <p role="alert">{error}</p>}
      {!data && !error && <p role="status">Loading workspace…</p>}
      {data && state && (
        <fieldset disabled={busy}>
          {tab === "Overview" && (
            <>
              <p className="overview-description">{task.description}</p>
              <dl className="overview-meta">
                <div>
                  <dt><UserRound size={15} aria-hidden />Assignee</dt>
                  <dd>{task.assignee}</dd>
                </div>
                <div>
                  <dt><CalendarDays size={15} aria-hidden />Deadline</dt>
                  <dd>{formatTime(task.deadline)}</dd>
                </div>
                <div>
                  <dt><CircleDot size={15} aria-hidden />Status</dt>
                  <dd>{task.status}</dd>
                </div>
                <div>
                  <dt><ClipboardCheck size={15} aria-hidden />Review</dt>
                  <dd>{reviewLabels[state]}</dd>
                </div>
              </dl>
              {pending ? (
                <div className="entry">
                  <strong>
                    Extension requested · {formatTime(pending.proposed)}
                  </strong>
                  <p>{pending.reason}</p>
                  {manager && (
                    <div className="line">
                      {(["approved", "rejected"] as const).map((d) => (
                        <Button
                          key={d}
                          variant="outline"
                          onClick={() =>
                            send(
                              "/extensions/" + pending.id,
                              { decision: d },
                              "PATCH",
                            )
                          }
                        >
                          {d === "approved" ? "Approve" : "Reject"}
                        </Button>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                !manager && (
                  <form onSubmit={submit("/extensions")}>
                    <label>
                      Proposed deadline (WIB)
                      <input type="datetime-local" name="proposed" required />
                    </label>
                    <label>
                      Reason
                      <textarea name="reason" required />
                    </label>
                    <Button variant="outline">Request extension</Button>
                  </form>
                )
              )}
            </>
          )}
          {tab === "Progress" && (
            <>
              <strong>
                {data.percent}% · {data.completed} completed · {data.remaining}{" "}
                remaining
              </strong>
              <progress
                value={data.percent}
                max="100"
                aria-label="Checklist progress"
              />
              {data.subtasks.map((item) => (
                <div className="line" key={item.id}>
                  <label className="check">
                    <input
                      type="checkbox"
                      checked={item.done}
                      onChange={() =>
                        send(
                          "/subtasks/" + item.id,
                          { done: !item.done },
                          "PATCH",
                        )
                      }
                    />
                    {item.title}
                  </label>
                  <button
                    aria-label={"Remove " + item.title}
                    onClick={() =>
                      send("/subtasks/" + item.id, undefined, "DELETE")
                    }
                  >
                    <X size={16} />
                  </button>
                </div>
              ))}
              <form onSubmit={submit("/subtasks")}>
                <label>
                  New subtask
                  <input name="title" required />
                </label>
                <Button variant="outline">Add subtask</Button>
              </form>
              {!manager && (
                <form onSubmit={submit("/notes")}>
                  {["completed", "current", "blockers"].map((n) => (
                    <label key={n} className="capitalize">
                      {n}
                      <input name={n} required />
                    </label>
                  ))}
                  <Button>Post progress</Button>
                </form>
              )}
              <History
                events={data.events.filter((e) => e.kind === "Progress note")}
              />
            </>
          )}
          {tab === "Evidence" && (
            <>
              <strong>{reviewLabels[state]}</strong>
              {data.files.map((file) => (
                <Attachment key={file.id} file={file} path={path} fail={fail} />
              ))}
              {!data.files.length && <p>No evidence uploaded yet.</p>}
              {!manager && editable && (
                <>
                  <form onSubmit={submit("/evidence")}>
                    <label>
                      PNG, JPEG or PDF · up to 5 MiB
                      <input
                        type="file"
                        name="file"
                        accept="image/png,image/jpeg,application/pdf"
                        required
                      />
                    </label>
                    <Button variant="outline">Upload evidence</Button>
                  </form>
                  <Button
                    disabled={
                      !data.files.some(
                        (f) =>
                          f.revision === data.task.revision + 1 &&
                          f.actor_id === me.id,
                      )
                    }
                    onClick={() => send("/submissions", {})}
                  >
                    Submit for review
                  </Button>
                </>
              )}
              {manager && state === "pending_review" && (
                <form onSubmit={submit("/reviews")}>
                  <label>
                    Decision
                    <select name="decision">
                      <option value="revision_required">
                        Request revisions
                      </option>
                      <option value="approved">Approve submission</option>
                    </select>
                  </label>
                  <label>
                    Review comment
                    <textarea name="comment" required />
                  </label>
                  <Button>Send review</Button>
                </form>
              )}
              <History
                events={data.events.filter((e) => e.kind === "Work reviewed")}
              />
            </>
          )}
          {tab === "Discussion" && (
            <>
              <form onSubmit={submit("/messages")}>
                <label>
                  Discussion &amp; feedback
                  <textarea
                    name="message"
                    required
                    placeholder="Share an update or reply…"
                  />
                </label>
                <Button>Send message</Button>
              </form>
              {!messages.length && <p>No messages yet.</p>}
              <History events={messages} />
            </>
          )}
          {tab === "Activity" && <History events={data.events} />}
        </fieldset>
      )}
    </section>
  );
}
