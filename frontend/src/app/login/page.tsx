"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, Eye, EyeOff } from "lucide-react";
import { Brand, Button } from "@/components/ui";

export default function Login() {
  const router = useRouter();
  const [visible, show] = useState(false);
  const [busy, pending] = useState(false);
  const [error, fail] = useState(false);
  return <main className="login">
    <form className="panel lit" onSubmit={e=>{
      e.preventDefault();
      const form = new FormData(e.currentTarget);
      const ok = String(form.get("email")).trim().toLowerCase()==="ayu@example.com" && form.get("password")==="preview";
      fail(!ok);
      if(ok) { pending(true); router.replace("/tasks"); }
    }}>
      <Brand/>
      <h1>Welcome back</h1>
      <p className="muted">Sign in to your workspace.</p>
      <label>Email<input className="lit" name="email" type="email" autoComplete="username" required defaultValue="ayu@example.com"/></label>
      <label htmlFor="password">Password</label>
      <div className="relative">
        <input id="password" className="lit pr-12" name="password" type={visible?"text":"password"} autoComplete="current-password" required defaultValue="preview"/>
        <button type="button" className="icon absolute right-0 top-0" aria-label={visible?"Hide password":"Show password"} aria-pressed={visible} onClick={()=>show(!visible)}>{visible?<EyeOff/>:<Eye/>}</button>
      </div>
      {error && <p role="alert">Use the demo email and password below.</p>}
      <Button magnetic disabled={busy} className="w-full mt-6">{busy?"Signing in…":"Sign in"}<ArrowRight size={17}/></Button>
      <p className="hint">Local demo · ayu@example.com / preview</p>
    </form>
  </main>;
}
