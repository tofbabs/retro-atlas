"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "@/lib/api";
import { createClient } from "@/lib/supabase/client";
import type { ChosenStep, SimulatorDetail } from "@/lib/types";

async function currentAccessToken(): Promise<string | null> {
  const supabase = createClient();
  if (!supabase) return null;
  const {
    data: { session },
  } = await supabase.auth.getSession();
  return session?.access_token ?? null;
}

interface Props {
  simulatorId: string;
}

interface RunSnapshot {
  overlapRequired: number;
  totalSteps: number;
  distractorsTaken: number;
  yourChain: string[];
  optimalChain: string[];
  overlapSet: Set<string>;
}

export function SimulatorFlow({ simulatorId }: Props) {
  const [sim, setSim] = useState<SimulatorDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [chosen, setChosen] = useState<ChosenStep[]>([]);
  const [stepIndex, setStepIndex] = useState(0);
  const [done, setDone] = useState(false);
  const [snapshot, setSnapshot] = useState<RunSnapshot | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [runId, setRunId] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .simulator(simulatorId)
      .then((s) => !cancelled && setSim(s))
      .catch((e: Error) => !cancelled && setError(e.message));
    return () => {
      cancelled = true;
    };
  }, [simulatorId]);

  const currentPrompt = useMemo(() => {
    if (!sim) return null;
    if (stepIndex >= sim.canonical_resolution.length) return null;
    const step = sim.canonical_resolution[stepIndex];
    const options = shuffle([
      { action: step.action, isDistractor: false, order: step.order },
      ...pickDistractors(sim.distractors, 2).map((d) => ({
        action: d,
        isDistractor: true,
        order: null,
      })),
    ]);
    return { step, options };
  }, [sim, stepIndex]);

  const resetRun = useCallback(() => {
    setChosen([]);
    setStepIndex(0);
    setDone(false);
    setSnapshot(null);
    setRunId(null);
  }, []);

  const finish = useCallback(
    async (finalChosen: ChosenStep[]) => {
      if (!sim) return;
      const optimalChain = sim.canonical_resolution.map((s) => s.action);
      const chosenActionSet = new Set(finalChosen.map((s) => s.action));
      const overlapSet = new Set(
        optimalChain.filter((a) => chosenActionSet.has(a))
      );
      const snap: RunSnapshot = {
        overlapRequired: overlapSet.size,
        totalSteps: finalChosen.length,
        distractorsTaken: finalChosen.filter((s) => s.is_distractor).length,
        yourChain: finalChosen.map((s) => s.action),
        optimalChain,
        overlapSet,
      };
      setSnapshot(snap);
      setDone(true);

      setSubmitting(true);
      try {
        const token = await currentAccessToken();
        const run = await api.createRun(sim.id, finalChosen, token);
        setRunId(run.id);
      } catch {
        // best-effort persistence — display continues either way
      } finally {
        setSubmitting(false);
      }
    },
    [sim]
  );

  const choose = useCallback(
    (option: { action: string; isDistractor: boolean; order: number | null }) => {
      if (!sim) return;
      const chosenStep: ChosenStep = {
        action: option.action,
        is_distractor: option.isDistractor,
        matched_step_order: option.order,
      };
      const nextChosen = [...chosen, chosenStep];
      setChosen(nextChosen);
      if (!option.isDistractor) {
        const next = stepIndex + 1;
        if (next >= sim.canonical_resolution.length) {
          finish(nextChosen);
        } else {
          setStepIndex(next);
        }
      }
    },
    [chosen, finish, sim, stepIndex]
  );

  if (error)
    return (
      <div className="panel p-6 text-high">
        {error}. Check the API base URL.
      </div>
    );
  if (!sim) return <div className="panel p-6 text-muted">Loading simulator…</div>;

  return (
    <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_320px]">
      <section className="panel p-6">
        <p className="text-xs uppercase tracking-widest text-muted">Simulator</p>
        <h1 className="text-xl font-semibold mt-1">{sim.title}</h1>
        <p className="text-muted mt-2 whitespace-pre-line">{sim.opening_prompt}</p>

        {!done && currentPrompt ? (
          <div className="mt-6">
            <h2 className="text-sm uppercase tracking-widest text-muted mb-3">
              Decision {stepIndex + 1} / {sim.canonical_resolution.length}
            </h2>
            <ul className="grid gap-2">
              {currentPrompt.options.map((opt) => (
                <li key={opt.action}>
                  <button
                    className="w-full text-left panel p-4 hover:shadow-md transition-shadow"
                    onClick={() => choose(opt)}
                  >
                    {opt.action}
                  </button>
                </li>
              ))}
            </ul>
          </div>
        ) : null}

        {done && snapshot ? (
          <Debrief snapshot={snapshot} sim={sim} runId={runId} submitting={submitting} />
        ) : null}

        <div className="mt-8 flex gap-3">
          <button className="btn-ghost" onClick={resetRun}>
            Restart
          </button>
          <Link className="btn-ghost" href={`/incident/${sim.incident_id}`}>
            Back to incident
          </Link>
        </div>
      </section>

      <aside className="panel p-6">
        <h2 className="text-sm uppercase tracking-widest text-muted mb-3">Run stats</h2>
        <Stat label="Questions answered" value={chosen.length} />
        <Stat
          label="Detours"
          value={chosen.filter((s) => s.is_distractor).length}
        />
        <Stat label="Signals matched" value={countMatched(chosen)} />
        <Stat label="Shortest known path" value={sim.shortest_path} muted />
      </aside>
    </div>
  );
}

function Debrief({
  snapshot,
  sim,
  runId,
  submitting,
}: {
  snapshot: RunSnapshot;
  sim: SimulatorDetail;
  runId: string | null;
  submitting: boolean;
}) {
  const extraSteps = Math.max(0, snapshot.totalSteps - sim.shortest_path);
  return (
    <div className="mt-6">
      <p>
        <strong>Resolution reached.</strong> You completed this scenario in{" "}
        {snapshot.totalSteps} decisions.
      </p>
      <p className="text-muted mt-1">
        Shortest known path is {sim.shortest_path} decisions. Additional detours:{" "}
        {extraSteps}.
      </p>
      <p className="text-muted mt-1">
        Required-step overlap: {snapshot.overlapRequired} / {snapshot.optimalChain.length}.
      </p>

      <div className="grid gap-4 md:grid-cols-2 mt-5">
        <div>
          <h3 className="text-sm uppercase tracking-widest text-muted mb-2">
            Your decision chain
          </h3>
          <ol className="pl-5 space-y-1 text-sm list-decimal">
            {snapshot.yourChain.map((a, i) => (
              <li key={`${a}-${i}`} className={snapshot.overlapSet.has(a) ? "text-accent" : "text-medium"}>
                {a}
              </li>
            ))}
          </ol>
        </div>
        <div>
          <h3 className="text-sm uppercase tracking-widest text-muted mb-2">
            Optimal decision chain
          </h3>
          <ol className="pl-5 space-y-1 text-sm list-decimal">
            {snapshot.optimalChain.map((a) => (
              <li key={a} className={snapshot.overlapSet.has(a) ? "text-accent" : "text-high"}>
                {a}
              </li>
            ))}
          </ol>
        </div>
      </div>

      <p className="text-muted text-xs mt-4">
        {submitting
          ? "Saving run…"
          : runId
            ? `Run saved as ${runId.slice(0, 8)}.`
            : "Run was not saved (API unreachable). Your local debrief still stands."}
      </p>
    </div>
  );
}

function Stat({
  label,
  value,
  muted,
}: {
  label: string;
  value: number;
  muted?: boolean;
}) {
  return (
    <div className="mb-3">
      <p className="text-xs uppercase tracking-widest text-muted">{label}</p>
      <p className={`text-2xl font-semibold ${muted ? "text-muted" : ""}`}>{value}</p>
    </div>
  );
}

function shuffle<T>(input: T[]): T[] {
  const clone = [...input];
  for (let i = clone.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [clone[i], clone[j]] = [clone[j], clone[i]];
  }
  return clone;
}

function pickDistractors(pool: string[], count: number): string[] {
  return shuffle(pool).slice(0, count);
}

function countMatched(chosen: ChosenStep[]): number {
  return chosen.filter((s) => !s.is_distractor).length;
}
