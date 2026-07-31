import Link from "next/link";
import { notFound } from "next/navigation";
import { api } from "@/lib/api";
import { impactColor, impactLabel } from "@/lib/impact";

interface Params {
  params: Promise<{ id: string }>;
}

export default async function IncidentPage({ params }: Params) {
  const { id } = await params;
  let incident;
  try {
    incident = await api.incident(id);
  } catch {
    notFound();
  }
  if (!incident) notFound();

  return (
    <article className="panel p-6 max-w-4xl mx-auto">
      <p className="text-sm text-muted">
        <span className={`sev-dot ${impactColor[incident.impact]}`} />
        {impactLabel[incident.impact]} · {incident.company} · {incident.category} ·{" "}
        {new Date(incident.date).toLocaleDateString()}
      </p>
      <h1 className="text-2xl font-semibold mt-1">{incident.title}</h1>

      <section className="mt-6">
        <h2 className="uppercase tracking-widest text-muted text-[0.72rem] mb-2">
          What happened
        </h2>
        <p className="whitespace-pre-line">{incident.summary}</p>
      </section>

      <section className="mt-6">
        <h2 className="uppercase tracking-widest text-muted text-[0.72rem] mb-2">Impact</h2>
        <ul className="list-disc pl-5 space-y-1">
          {incident.impact_details.map((s) => (
            <li key={s}>{s}</li>
          ))}
        </ul>
      </section>

      <section className="mt-6">
        <h2 className="uppercase tracking-widest text-muted text-[0.72rem] mb-2">
          Key learnings
        </h2>
        <ul className="list-disc pl-5 space-y-1">
          {incident.learnings.map((s) => (
            <li key={s}>{s}</li>
          ))}
        </ul>
      </section>

      <div className="mt-8 flex flex-wrap gap-3">
        <a
          className="btn-ghost"
          href={incident.source_url}
          target="_blank"
          rel="noreferrer"
        >
          Original postmortem
        </a>
        {incident.simulator_id ? (
          <Link className="btn-solid" href={`/simulator/${incident.simulator_id}`}>
            Try the simulator
          </Link>
        ) : null}
        <Link className="btn-ghost" href="/">
          Back to incidents
        </Link>
      </div>
    </article>
  );
}
