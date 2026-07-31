import Link from "next/link";
import { isSupabaseConfigured } from "@/lib/supabase/config";
import { getServerUser } from "@/lib/supabase/server";
import { SignOutButton } from "./sign-out-button";

/**
 * Header auth control. Server component so the signed-in state is correct on
 * first paint. Renders nothing until Supabase is configured.
 */
export async function AuthNav() {
  if (!isSupabaseConfigured) return null;

  const user = await getServerUser();

  if (!user) {
    return (
      <Link href="/login" className="btn-solid text-sm">
        Sign in
      </Link>
    );
  }

  return (
    <div className="flex items-center gap-3">
      <span className="text-muted text-sm hidden sm:inline">{user.email}</span>
      <SignOutButton />
    </div>
  );
}
