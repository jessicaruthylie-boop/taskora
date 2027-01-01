import { useEffect, useRef, useState } from "react";
import { Dialog } from "radix-ui";
import {
  ArrowUp, ArrowUpRight, CalendarClock, CircleCheck, CircleDashed, CircleDot,
  ClockAlert, UserRoundSearch, Sparkles, X, RotateCcw,
} from "lucide-react";
import { useRouter } from "next/navigation";
import { isAxiosError } from "axios";
import { api, errorText, formatTime, type TaskResponse } from "@/lib/api";
import "./task-assistant.css";

const team = [
  ["Team progress", "How is the team's progress?"],
  ["Priorities", "Which tasks should I prioritize?"],
  ["Overdue tasks", "Which tasks are overdue?"],
  ["Active workload", "Who has the most active tasks?"],
  ["Awaiting review", "Which tasks need my review?"],
  ["Today’s activity", "Summarize today's team activity."],
];
const personal = [
  ["Today’s priorities", "What should I work on today?"],
  ["My assignments", "What tasks are assigned to me?"],
  ["Overdue tasks", "Which of my tasks are overdue?"],
  ["Open subtasks", "What subtasks have I not completed?"],
  ["Latest feedback", "What is my latest Project Manager feedback?"],
  ["Weekly recap", "Summarize my progress this week."],
];
const shared = [
  ["Unfinished tasks", "Which tasks are still open?"],
  ["Completed count", "How many tasks are done?"],
  ["Due today", "Which tasks are due today?"],
  ["In progress", "Which tasks are in progress?"],
  ["Overdue tasks", "Which tasks are overdue?"],
  ["Find assignee", "Who owns "],
];
const icons = [CircleDashed, CircleCheck, CalendarClock, CircleDot, ClockAlert, UserRoundSearch];
type Props = { manager: boolean; openTask: (id: number) => void };
type Card = Pick<TaskResponse, "id" | "title" | "status" | "deadline"> & {
  assignee: string; progress: number | null; review: string | null;
};
type Result = {
  summary?: string; answer: string; cards: Card[];
  context: { task_id: number | null; person_id: number | null; kind: string } | null;
};
type Turn = Result & { question: string };

export function TaskAssistant({ manager, openTask }: Props) {
  const [open, setOpen] = useState(false);
  const [session, reset] = useState(0);
  const selected = useRef<number | null>(null);
  return (
    <Dialog.Root open={open} onOpenChange={setOpen}>
      <Dialog.Trigger className="ask-task" aria-label="Ask Taskora" title="Ask Taskora">
        <Sparkles size={17} aria-hidden />
        <span>Ask Taskora</span>
      </Dialog.Trigger>
      <Dialog.Portal>
        <Dialog.Overlay className="overlay" />
        <Dialog.Content className="panel modal assistant" onCloseAutoFocus={() => {
          const id = selected.current;
          selected.current = null;
          if (id) requestAnimationFrame(() => openTask(id));
        }}>
          <div className="assistant-top">
            <Sparkles size={20} aria-hidden />
            <Dialog.Title>Ask Taskora</Dialog.Title>
            <span className="local-tag">Local AI</span>
            <button className="icon" aria-label="Clear conversation" title="Clear conversation"
              onClick={() => reset((n) => n + 1)}>
              <RotateCcw size={16} />
            </button>
            <Dialog.Close className="icon" aria-label="Close assistant"><X size={18} /></Dialog.Close>
          </div>
          <Conversation key={session} manager={manager} openTask={(id) => {
            selected.current = id;
            setOpen(false);
          }} />
          <Dialog.Description className="chat-note">
            Read only · Closing clears the conversation
          </Dialog.Description>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

function Conversation({ manager, openTask }: Props) {
  const [draft, setDraft] = useState("");
  const [general, setGeneral] = useState(false);
  const [turns, setTurns] = useState<Turn[]>([]);
  const [pending, setPending] = useState("");
  const [error, setError] = useState("");
  const request = useRef<AbortController | null>(null);
  const log = useRef<HTMLDivElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const router = useRouter();
  const choices = general ? shared : manager ? team : personal;
  const context = turns.at(-1)?.context;
  useEffect(() => () => request.current?.abort(), []);
  useEffect(() => {
    if (pending || turns.length) log.current?.lastElementChild?.scrollIntoView({ block: "start" });
  }, [turns, pending]);

  async function ask(value: string) {
    const question = value.trim();
    if (!question || request.current) return;
    input.current?.focus({ preventScroll: true });
    const controller = new AbortController();
    request.current = controller;
    setPending(question);
    setError("");
    setDraft("");
    try {
      const { data } = await api.post<Result>("/chat", { question, context },
        { signal: controller.signal, timeout: 42000 });
      setTurns((old) => [...old.slice(-9), { question, ...data }]);
    } catch (e) {
      if (controller.signal.aborted) return;
      if (isAxiosError(e) && e.response?.status === 401) router.replace("/login");
      else {
        setDraft(question);
        setError(errorText(e));
      }
    } finally {
      request.current = null;
      setPending("");
    }
  }

  function choose(question: string) {
    if (question !== "Who owns ") return void ask(question);
    setDraft(question + "task title");
    input.current?.focus();
    requestAnimationFrame(() => input.current?.setSelectionRange(question.length, question.length + 10));
  }

  return (
    <>
      <div className="chat-log" role="log" aria-label="Conversation" ref={log} tabIndex={0}>
        {!turns.length && !pending && (
          <div className="chat-start">
            <h3>What’s <em>on your list?</em></h3>
            <p>Ask in English or Indonesian.</p>
            <div className="chat-shortcuts">
              {choices.map(([label, question], index) => {
                const Icon = icons[index];
                return (
                  <button key={label} onClick={() => choose(question)}>
                    <Icon size={18} aria-hidden />{label}<ArrowUpRight size={16} aria-hidden />
                  </button>
                );
              })}
            </div>
            <button className="change-prompts" onClick={() => setGeneral(!general)}>
              {general ? "Back to suggestions" : "More task questions"} →
            </button>
          </div>
        )}
        {turns.map((turn, index) => (
          <div className="exchange" key={index}>
            <p className="question">{turn.question}</p>
            <div className="reply">
              <Sparkles size={17} aria-hidden />
              <p>{turn.summary || turn.answer}</p>
            </div>
            {turn.cards.map((card) => (
              <button className="chat-card" key={card.id} onClick={() => openTask(card.id)}>
                <strong>#{card.id} · {card.title}</strong>
                <span>{card.status.replace("_", " ")}</span>
                <small>{card.assignee} · {formatTime(card.deadline)}</small>
                {card.progress !== null && (
                  <div className="meter">Checklist {card.progress}%
                    <progress aria-label="Checklist progress" value={card.progress} max={100} />
                  </div>
                )}
              </button>
            ))}
            {index === turns.length - 1 && !pending && context?.person_id && (
              <button className="follow-up" onClick={() => ask("Which ones are unfinished?")}>
                Which ones are unfinished?
              </button>
            )}
          </div>
        ))}
        {pending && <div className="exchange">
          <p className="question">{pending}</p>
          <div className="reply waiting"><Sparkles size={17} aria-hidden /><p>Checking tasks…</p></div>
        </div>}
      </div>
      {error && <p role="alert">{error}</p>}
      <form onSubmit={(e) => { e.preventDefault(); ask(draft); }}>
        <input ref={input} aria-label="Ask about tasks" placeholder="Ask about your tasks…"
          maxLength={500} value={draft} onChange={(e) => setDraft(e.target.value)} readOnly={!!pending} />
        <button className="icon" disabled={!!pending || !draft.trim()} aria-label="Send question">
          <ArrowUp size={20} aria-hidden />
        </button>
      </form>
    </>
  );
}
