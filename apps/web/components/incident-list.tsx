"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { api, type ListParams } from "@/lib/api";
import { impactColor, impactLabel } from "@/lib/impact";
import type { Facets, IncidentSummary, PaginatedIncidents } from "@/lib/types";

const defaultParams: ListParams = { sort: "date_desc", page: 1, page_size: 10 };

export function IncidentList() {
  const [params, setParams] = useState<ListParams>(defaultParams);
  const [data, setData] = useState<PaginatedIncidents | null>(null);
  const [facets, setFacets] = useState<Facets | null>(null);
  const [selected, setSelected] = useState<IncidentSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.facets().then(setFacets).catch(() => setFacets(null));
  }, []);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    api
      .listIncidents(params)
      .then((d) => {
        if (cancelled) return;
        setData(d);
        setError(null);
        if (!selected && d.items.length) setSelected(d.items[0]);
      })
      .catch((e: Error) => !cancelled && setError(e.message))
      .finally(() => !cancelled && setLoading(false));
    return () => {
      cancelled = true;
    };
  }, [params]); // eslint-disable-line react-hooks/exhaustive-deps

  const totalPages = data?.total_pages ?? 1;
  const patch = (delta: Partial<ListParams>) =>
    setParams((p) => ({ ...p, ...delta, page: delta.page ?? 1 }));

  return (
    <div className="grid gap-4 grid-cols-1 lg:grid-cols-[280px_minmax(0,1fr)_360px]">
      <aside className="panel p-5">
        <h2 className="text-base font-semibold mb-2">Filters</h2>
        <SearchBox onSearch={(q) => patch({ q })} />
        <Select
          label="Industry"
          value={params.industry ?? "all"}
          options={["all", ...(facets?.industries ?? [])]}
          onChange={(v) => patch({ industry: v })}
        />
        <Select
          label="Category"
          value={params.category ?? "all"}
          options={["all", ...(facets?.categories ?? [])]}
          onChange={(v) => patch({ category: v })}
        />
        <Select
          label="Impact"
          value={params.impact ?? "all"}
          options={["all", "low", "medium", "high"]}
          onChange={(v) => patch({ impact: v })}
        />
        <Select
          label="Year"
          value={params.year ? String(params.year) : "all"}
          options={["all", ...((facets?.years ?? []).map(String))]}
          onChange={(v) => patch({ year: v === "all" ? undefined : Number(v) })}
        />
        <Select
          label="Sort"
          value={params.sort ?? "date_desc"}
          options={["date_desc", "date_asc", "impact_desc"]}
          renderOption={(v) =>
            v === "date_desc"
              ? "Newest first"
              : v === "date_asc"
                ? "Oldest first"
                : "Highest impact"
          }
          onChange={(v) => patch({ sort: v as ListParams["sort"] })}
        />
        <Select
          label="Page size"
          value={String(params.page_size ?? 10)}
          options={["5", "10", "20"]}
          renderOption={(v) => `${v} per page`}
          onChange={(v) => patch({ page_size: Number(v) })}
        />

        <div className="mt-6 border-t border-line pt-4 text-sm">
          <h3 className="uppercase tracking-widest text-muted text-[0.72rem] mb-2">
            Severity legend
          </h3>
          {(["low", "medium", "high"] as const).map((k) => (
            <div key={k} className="flex items-center py-1">
              <span className={`sev-dot ${impactColor[k]}`} /> {impactLabel[k]}
            </div>
          ))}
        </div>
      </aside>

      <section className="panel p-5 min-w-0">
        <div className="flex items-baseline justify-between mb-3">
          <div>
            <h2 className="text-base font-semibold">Incidents</h2>
            <p className="text-muted text-sm">
              {data ? `${data.total} matches` : loading ? "Loading…" : "—"}
            </p>
          </div>
        </div>

        {error && (
          <div className="text-high text-sm mb-3">
            {error}. Check the API is running at{" "}
            <code>{process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000"}</code>.
          </div>
        )}

        <ul className="grid gap-3">
          {(data?.items ?? []).map((it) => (
            <li key={it.id}>
              <button
                type="button"
                onClick={() => setSelected(it)}
                className={`w-full text-left panel p-4 transition-shadow hover:shadow-md ${
                  selected?.id === it.id ? "ring-1 ring-accent" : ""
                }`}
              >
                <div className="flex justify-between items-baseline gap-3">
                  <div>
                    <p className="text-xs text-muted">
                      <span className={`sev-dot ${impactColor[it.impact]}`} />
                      {it.company} · {it.industry} · {it.category} ·{" "}
                      {new Date(it.date).getFullYear()}
                    </p>
                    <h3 className="mt-1 font-semibold">{it.title}</h3>
                  </div>
                  <span className="text-xs text-muted whitespace-nowrap">
                    {new Date(it.date).toLocaleDateString()}
                  </span>
                </div>
                <p className="text-sm mt-2 line-clamp-2 text-muted">{it.summary}</p>
              </button>
            </li>
          ))}
        </ul>

        <div className="flex justify-between items-center mt-4">
          <button
            className="btn-ghost"
            disabled={(params.page ?? 1) <= 1}
            onClick={() => patch({ page: (params.page ?? 1) - 1 })}
          >
            Previous
          </button>
          <p className="text-muted text-sm">
            Page {data?.page ?? 1} of {totalPages}
          </p>
          <button
            className="btn-ghost"
            disabled={(params.page ?? 1) >= totalPages}
            onClick={() => patch({ page: (params.page ?? 1) + 1 })}
          >
            Next
          </button>
        </div>
      </section>

      <aside className="panel p-5 min-w-0">
        {selected ? <DetailCard incidentId={selected.id} /> : <Empty />}
      </aside>
    </div>
  );
}

function Empty() {
  return (
    <div>
      <h2 className="text-base font-semibold">Select an incident</h2>
      <p className="text-muted text-sm mt-1">
        Choose any card to inspect details and continue to the full incident page or simulator.
      </p>
    </div>
  );
}

function DetailCard({ incidentId }: { incidentId: string }) {
  const [detail, setDetail] = useState<
    | (import("@/lib/types").IncidentDetail & { simulator_id: string | null })
    | null
  >(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .incident(incidentId)
      .then((d) => !cancelled && setDetail(d))
      .catch((e: Error) => !cancelled && setErr(e.message));
    return () => {
      cancelled = true;
    };
  }, [incidentId]);

  if (err) return <p className="text-high text-sm">{err}</p>;
  if (!detail) return <p className="text-muted text-sm">Loading…</p>;

  return (
    <article>
      <p className="text-xs text-muted">
        {detail.company} · {detail.category} ·{" "}
        {new Date(detail.date).toLocaleDateString()}
      </p>
      <h2 className="mt-1 text-lg font-semibold">{detail.title}</h2>

      <Section title="What happened">
        <p className="text-sm">{detail.summary}</p>
      </Section>

      <Section title="Impact">
        <ul className="list-disc pl-4 text-sm space-y-1">
          {detail.impact_details.map((s) => (
            <li key={s}>{s}</li>
          ))}
        </ul>
      </Section>

      <Section title="Key learnings">
        <ul className="list-disc pl-4 text-sm space-y-1">
          {detail.learnings.map((s) => (
            <li key={s}>{s}</li>
          ))}
        </ul>
      </Section>

      <div className="mt-5 space-y-2 text-sm">
        <a
          className="block text-accent underline"
          href={detail.source_url}
          target="_blank"
          rel="noreferrer"
        >
          Open original postmortem
        </a>
        <Link className="block text-accent underline" href={`/incident/${detail.id}`}>
          Open incident page
        </Link>
        {detail.simulator_id ? (
          <Link
            className="block text-accent underline"
            href={`/simulator/${detail.simulator_id}`}
          >
            Try simulator for this incident
          </Link>
        ) : null}
      </div>
    </article>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="mt-4">
      <h3 className="uppercase tracking-widest text-muted text-[0.72rem] mb-1">{title}</h3>
      {children}
    </section>
  );
}

function SearchBox({ onSearch }: { onSearch: (q: string) => void }) {
  const [value, setValue] = useState("");
  return (
    <label className="block">
      <span className="field-label">Search</span>
      <input
        type="search"
        value={value}
        placeholder="Incident, company, or keyword…"
        onChange={(e) => {
          const v = e.target.value;
          setValue(v);
          onSearch(v);
        }}
        className="w-full border border-line rounded-xl px-3 py-2 bg-panel"
      />
    </label>
  );
}

function Select({
  label,
  value,
  options,
  onChange,
  renderOption,
}: {
  label: string;
  value: string;
  options: string[];
  onChange: (v: string) => void;
  renderOption?: (v: string) => string;
}) {
  const rendered = useMemo(
    () => options.map((o) => ({ v: o, label: renderOption ? renderOption(o) : cap(o) })),
    [options, renderOption]
  );
  return (
    <label className="block">
      <span className="field-label">{label}</span>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full border border-line rounded-xl px-3 py-2 bg-panel"
      >
        {rendered.map((o) => (
          <option key={o.v} value={o.v}>
            {o.label}
          </option>
        ))}
      </select>
    </label>
  );
}

function cap(s: string): string {
  if (s === "all") return "All";
  return s.charAt(0).toUpperCase() + s.slice(1);
}
