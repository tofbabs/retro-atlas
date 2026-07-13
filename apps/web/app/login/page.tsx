"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { createClient } from "@/lib/supabase/client";
import { isSupabaseConfigured } from "@/lib/supabase/config";

type Mode = "sign-in" | "sign-up";

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState<Mode>("sign-in");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  if (!isSupabaseConfigured) {
    return (
      <div className="panel p-6 max-w-md mx-auto">
        <h1 className="text-lg font-semibold">Sign-in not configured</h1>
        <p className="text-muted text-sm mt-2">
          This deployment has no Supabase credentials yet. Set{" "}
          <code>NEXT_PUBLIC_SUPABASE_URL</code> and{" "}
          <code>NEXT_PUBLIC_SUPABASE_ANON_KEY</code> to enable email and Google
          sign-in. Browsing and anonymous simulator runs work without it.
        </p>
        <Link href="/" className="btn-ghost mt-5 inline-flex">
          Back to incidents
        </Link>
      </div>
    );
  }

  async function withEmail(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setStatus(null);
    setBusy(true);
    const supabase = createClient();
    if (!supabase) return;
    try {
      if (mode === "sign-up") {
        const { error } = await supabase.auth.signUp({
          email,
          password,
          options: { emailRedirectTo: `${window.location.origin}/auth/callback` },
        });
        if (error) throw error;
        setStatus("Check your email to confirm your account, then sign in.");
      } else {
        const { error } = await supabase.auth.signInWithPassword({ email, password });
        if (error) throw error;
        router.push("/");
        router.refresh();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setBusy(false);
    }
  }

  async function withGoogle() {
    setError(null);
    const supabase = createClient();
    if (!supabase) return;
    const { error } = await supabase.auth.signInWithOAuth({
      provider: "google",
      options: { redirectTo: `${window.location.origin}/auth/callback` },
    });
    if (error) setError(error.message);
  }

  return (
    <div className="panel p-6 max-w-md mx-auto">
      <h1 className="text-lg font-semibold">
        {mode === "sign-in" ? "Sign in" : "Create your account"}
      </h1>
      <p className="text-muted text-sm mt-1">
        Track the incidents you replay and revisit your runs.
      </p>

      <button onClick={withGoogle} className="btn-ghost w-full mt-5" type="button">
        Continue with Google
      </button>

      <div className="flex items-center gap-3 my-4 text-muted text-xs">
        <span className="h-px bg-line flex-1" /> or <span className="h-px bg-line flex-1" />
      </div>

      <form onSubmit={withEmail} className="grid gap-3">
        <label className="block">
          <span className="field-label">Email</span>
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full border border-line rounded-xl px-3 py-2 bg-panel"
            autoComplete="email"
          />
        </label>
        <label className="block">
          <span className="field-label">Password</span>
          <input
            type="password"
            required
            minLength={6}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full border border-line rounded-xl px-3 py-2 bg-panel"
            autoComplete={mode === "sign-in" ? "current-password" : "new-password"}
          />
        </label>
        <button className="btn-solid w-full" disabled={busy} type="submit">
          {busy ? "Working…" : mode === "sign-in" ? "Sign in" : "Sign up"}
        </button>
      </form>

      {status && <p className="text-accent text-sm mt-3">{status}</p>}
      {error && <p className="text-high text-sm mt-3">{error}</p>}

      <button
        type="button"
        className="text-accent text-sm underline mt-4"
        onClick={() => {
          setMode(mode === "sign-in" ? "sign-up" : "sign-in");
          setError(null);
          setStatus(null);
        }}
      >
        {mode === "sign-in"
          ? "Need an account? Sign up"
          : "Already have an account? Sign in"}
      </button>
    </div>
  );
}
