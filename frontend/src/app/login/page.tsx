"use client";

import { notifySessionChange, useSessionSync } from "@/lib/session";
import { api, errorText } from "@/lib/api";
import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, Eye, EyeOff, Mail, LockKeyhole } from "lucide-react";
import { Brand, Button } from "@/components/ui";
import { Input } from "@/components/ui/input";

export default function Login() {
  useSessionSync();
  const router = useRouter();
  const [visible, show] = useState(false);
  const [busy, pending] = useState(false);
  const [error, fail] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    api
      .get("/auth/me", { signal: controller.signal })
      .then(() => router.replace("/tasks"))
      .catch(() => {});
    return () => controller.abort();
  }, [router]);
  return (
    <main className="login">
      <form
        className="panel lit"
        onSubmit={async (e) => {
          e.preventDefault();
          const form = new FormData(e.currentTarget);
          if (busy) return;
          pending(true);
          fail("");
          try {
            await api.post("/auth/login", {
              email: String(form.get("email")).trim(),
              password: form.get("password"),
            });
            notifySessionChange();
            router.replace("/tasks");
          } catch (e) {
            fail(errorText(e));
            pending(false);
          }
        }}
      >
        <Brand />
        <h1>Welcome back</h1>
        <p className="muted">Sign in to your workspace.</p>
        <label>
          Email
          <span className="login-input">
            <Mail size={17} aria-hidden />
            <Input
              name="email"
              type="email"
              autoComplete="username"
              required
              placeholder="you@taskora.com"
            />
          </span>
        </label>
        <label htmlFor="password">Password</label>
        <div className="login-input">
          <LockKeyhole size={17} aria-hidden />
          <Input
            id="password"
            className="pr-12"
            name="password"
            placeholder="Enter your password"
            type={visible ? "text" : "password"}
            autoComplete="current-password"
            required
          />
          <button
            type="button"
            className="icon absolute right-0 top-0"
            aria-label={visible ? "Hide password" : "Show password"}
            aria-pressed={visible}
            onClick={() => show(!visible)}
          >
            {visible ? <EyeOff /> : <Eye />}
          </button>
        </div>
        {error && <p role="alert">{error}</p>}
        <Button magnetic disabled={busy} className="w-full mt-6">
          {busy ? "Signing in…" : "Sign in"}
          <ArrowRight size={17} />
        </Button>
      </form>
    </main>
  );
}
