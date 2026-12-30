"use client";

import { useEffect, useState } from "react";
import { Pause, Play, Plus } from "lucide-react";
import { cva } from "class-variance-authority";
import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function Brand() {
  return (
    <span className="brand">
      <svg
        viewBox="0 0 36 34"
        width="34"
        height="32"
        fill="currentColor"
        aria-hidden="true"
      >
        <path d="M6 2h30l-4 7H2zM2 12h12l-4 7H0zM18 12h12L18 33H6z" />
      </svg>
      Taskora
    </span>
  );
}

const variants = cva(
  "relative inline-flex items-center justify-center gap-2 rounded-lg text-sm font-medium",
  {
    variants: {
      variant: {
        default: "primary",
        outline: "secondary",
        destructive: "danger",
      },
    },
    defaultVariants: { variant: "default" },
  },
);

export function Button({
  variant,
  className,
  children,
  magnetic,
  ...props
}: React.ComponentProps<"button"> & {
  variant?: "default" | "outline" | "destructive";
  magnetic?: boolean;
}) {
  return (
    <button
      {...props}
      data-slot="button"
      className={twMerge(clsx(variants({ variant }), className))}
    >
      <span className="face lit" data-magnet={magnetic || undefined}>
        {children}
      </span>
    </button>
  );
}

export function NewTask({ open }: { open: () => void }) {
  return (
    <Button magnetic onClick={open}>
      <Plus size={18} />
      New task
    </Button>
  );
}

export function Ambient() {
  const [paused, setPaused] = useState(false);
  useEffect(() => {
    const media = matchMedia(
      "(hover:hover) and (pointer:fine) and (prefers-reduced-motion:no-preference)",
    );
    const root = document.documentElement;
    let frame = 0,
      x = 0,
      y = 0,
      tx = 0,
      ty = 0;
    let active = new Set<HTMLElement>();
    const visible = new Set<HTMLElement>();
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          const el = entry.target as HTMLElement;
          if (entry.isIntersecting && el.isConnected) visible.add(el);
          else visible.delete(el);
        }
      },
      { rootMargin: "64px" },
    );
    function track(node: Node, add: boolean) {
      if (!(node instanceof HTMLElement)) return;
      const update = (el: HTMLElement) => {
        if (add) observer.observe(el);
        else {
          observer.unobserve(el);
          visible.delete(el);
        }
      };
      if (node.matches(".lit")) update(node);
      node.querySelectorAll<HTMLElement>(".lit").forEach(update);
    }
    track(document.body, true);
    const changes = new MutationObserver((records) => {
      for (const record of records) {
        record.removedNodes.forEach((node) => track(node, false));
        record.addedNodes.forEach((node) => track(node, true));
      }
    });
    changes.observe(document.body, { childList: true, subtree: true });

    function clear(el: HTMLElement) {
      el.style.removeProperty("--lit");
      el.style.removeProperty("--shift");
    }
    function reset() {
      cancelAnimationFrame(frame);
      frame = 0;
      root.removeAttribute("data-light");
      active.forEach(clear);
      active.clear();
    }
    function draw() {
      frame = 0;
      x += (tx - x) * 0.32;
      y += (ty - y) * 0.32;
      const overlay = document.querySelector(
        '[role="dialog"],[role="alertdialog"],[role="menu"]',
      );
      const near = new Set<HTMLElement>();
      const targets = [...visible]
        .filter((el) => !overlay || overlay === el || overlay.contains(el))
        .map((el) => ({
          el,
          rect: (el.hasAttribute("data-magnet")
            ? el.parentElement!
            : el
          ).getBoundingClientRect(),
        }));
      document
        .querySelector<HTMLElement>(".sky")
        ?.style.setProperty("--spot", x + "px " + y + "px");
      for (const { el, rect: r } of targets) {
        const dx = x - r.left,
          dy = y - r.top;
        const distance = Math.hypot(
          Math.max(-dx, dx - r.width, 0),
          Math.max(-dy, dy - r.height, 0),
        );
        if (distance > 64 || !r.width) continue;
        near.add(el);
        el.style.setProperty("--local", dx + "px " + dy + "px");
        el.style.setProperty("--lit", String(1 - distance / 64));
        if (
          el.hasAttribute("data-magnet") &&
          !el.parentElement?.matches(":disabled")
        ) {
          const a = dx - r.width / 2,
            b = dy - r.height / 2;
          const scale =
            (4 * Math.max(0, 1 - distance / 40)) /
            Math.max(30, Math.hypot(a, b));
          el.style.setProperty("--shift", a * scale + "px " + b * scale + "px");
        }
      }
      active.forEach((el) => {
        if (!near.has(el)) clear(el);
      });
      active = near;
      if (Math.abs(tx - x) + Math.abs(ty - y) > 0.5)
        frame = requestAnimationFrame(draw);
    }
    function move(e: PointerEvent) {
      if (paused || !media.matches || e.pointerType === "touch") return reset();
      tx = e.clientX;
      ty = e.clientY;
      if (!root.hasAttribute("data-light")) {
        x = tx;
        y = ty;
        root.setAttribute("data-light", "");
      }
      if (!frame) frame = requestAnimationFrame(draw);
    }
    window.addEventListener("pointermove", move, { passive: true });
    const events = ["blur", "resize", "scroll", "pointercancel", "pointerdown"];
    events.forEach((name) => window.addEventListener(name, reset, true));
    document.addEventListener("pointerleave", reset);
    document.addEventListener("visibilitychange", reset);
    media.addEventListener("change", reset);
    return () => {
      changes.disconnect();
      observer.disconnect();
      reset();
      window.removeEventListener("pointermove", move);
      events.forEach((name) => window.removeEventListener(name, reset, true));
      document.removeEventListener("pointerleave", reset);
      document.removeEventListener("visibilitychange", reset);
      media.removeEventListener("change", reset);
    };
  }, [paused]);
  const label = paused ? "Resume ambient lighting" : "Pause ambient lighting";
  return (
    <>
      <div aria-hidden="true" className={paused ? "sky paused" : "sky"}>
        <div />
        <i />
        <b />
      </div>
      <button
        type="button"
        className="motion icon"
        aria-label={label}
        title={label}
        onClick={() => setPaused(!paused)}
      >
        {paused ? <Play size={14} /> : <Pause size={14} />}
      </button>
    </>
  );
}
