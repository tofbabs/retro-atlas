/**
 * Supabase is credentials-later: the whole app must build and run with these
 * env vars absent. Every Supabase entry point checks `isSupabaseConfigured`
 * first and degrades to an anonymous, read-only experience when it's false.
 */
export const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL ?? "";
export const SUPABASE_ANON_KEY = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY ?? "";

export const isSupabaseConfigured =
  SUPABASE_URL.length > 0 && SUPABASE_ANON_KEY.length > 0;
