import { useEffect, useRef, useState } from "react";
import { CircleCheck, CircleAlert, X } from "lucide-react";

export function Metric({ value, suffix = "" }: { value: number; suffix?: string }) {
  const element = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const node = element.current;
    if (!node) return;
    const start = Number(node.textContent);
    const motion = matchMedia("(prefers-reduced-motion: reduce)");
    let frame = 0;
    const since = performance.now();
    function render(time: number) {
      const t = motion.matches ? 1 : Math.min(1, Math.max(0, (time - since) / 360));
      const next = Math.round(start + (value - start) * (1 - (1 - t) ** 3));
      if (node) node.textContent = String(next);
      if (t < 1 && start !== value) frame = requestAnimationFrame(render);
    }
    render(since);
    return () => cancelAnimationFrame(frame);
  }, [value]);
  return (
    <strong>
      <span className="sr-only">{value}{suffix}</span>
      <b aria-hidden="true"><span ref={element} />{suffix}</b>
    </strong>
  );
}

export function TaskSkeleton() {
  return (
    <div className="task-skeleton" role="status">
      <span className="sr-only">Loading tasks…</span>
      {[0, 1, 2].map((i) => (
        <div key={i} aria-hidden="true"><i /><i /><i /><i /></div>
      ))}
    </div>
  );
}

export function Toast({ text, error, dismiss }: {
  text: string;
  error: boolean;
  dismiss: () => void;
}) {
  const [focused, focus] = useState(false);
  const [hovered, pause] = useState(false);
  const paused = focused || hovered;
  const close = useRef(dismiss);
  useEffect(() => { close.current = dismiss; }, [dismiss]);
  useEffect(() => {
    if (paused || error) return;
    const timer = window.setTimeout(() => close.current(), 4800);
    return () => window.clearTimeout(timer);
  }, [paused, error, text]);
  const Icon = error ? CircleAlert : CircleCheck;
  return (
    <div className="task-toast" data-error={error}
      onMouseEnter={() => pause(true)} onMouseLeave={() => pause(false)}
      onFocus={() => focus(true)} onBlur={() => focus(false)}>
      <Icon aria-hidden size={19} />
      <span role={error ? "alert" : "status"}>{text}</span>
      <button type="button" className="icon" aria-label="Dismiss notification" onClick={dismiss}>
        <X size={16} />
      </button>
    </div>
  );
}
