import { useState, type FormEvent } from "react";
import { triageLead } from "./api";
import type { CompanySize, InboundLead, LeadTriage } from "./types";

const EMPTY_LEAD: InboundLead = {
  name: "",
  email: "",
  company: "",
  role: "",
  company_size: "unknown",
  country: "",
  message: "",
  consent_to_contact: false,
};

const STATUS_LABEL: Record<LeadTriage["status"], string> = {
  do_not_contact: "Do not contact",
  human_handoff: "Hand off to a person",
  qualified: "Qualified",
  nurture: "Nurture",
};

const SIZES: CompanySize[] = ["unknown", "1-10", "11-50", "51-200", "201-1000", "1000+"];

export function LeadTriagePanel() {
  const [lead, setLead] = useState<InboundLead>(EMPTY_LEAD);
  const [result, setResult] = useState<LeadTriage | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const update = <K extends keyof InboundLead>(key: K, value: InboundLead[K]) =>
    setLead((current) => ({ ...current, [key]: value }));

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      setResult(await triageLead({ ...lead, country: lead.country.trim().toUpperCase() }));
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "The lead could not be triaged.");
    } finally {
      setLoading(false);
    }
  };

  const text = (key: "name" | "email" | "company" | "role" | "country", label: string, maxLength: number) => (
    <label className="triage-field">
      {label}
      <input value={lead[key]} maxLength={maxLength} onChange={(e) => update(key, e.target.value)} disabled={loading} />
    </label>
  );

  return (
    <section className="demo-panel" aria-labelledby="triage-title">
      <p className="eyebrow">INBOUND TRIAGE · NOTHING IS SENT</p>
      <h2 id="triage-title">Triage an inbound lead</h2>
      <p>Use synthetic or test details. Scout scores the lead against the default rubric, checks consent and opt-out, and drafts an unsent reply.</p>
      <form className="triage-form" onSubmit={submit}>
        {text("name", "Name", 120)}
        {text("email", "Email", 254)}
        {text("company", "Company", 160)}
        {text("role", "Role", 120)}
        <label className="triage-field">
          Company size
          <select value={lead.company_size} onChange={(e) => update("company_size", e.target.value as CompanySize)} disabled={loading}>
            {SIZES.map((size) => <option key={size} value={size}>{size}</option>)}
          </select>
        </label>
        {text("country", "Country code", 2)}
        <label className="triage-field triage-wide">
          Message
          <textarea rows={4} value={lead.message} maxLength={5000} onChange={(e) => update("message", e.target.value)} disabled={loading} />
        </label>
        <label className="triage-wide">
          <input type="checkbox" checked={lead.consent_to_contact} onChange={(e) => update("consent_to_contact", e.target.checked)} disabled={loading} />{" "}
          The lead agreed to be contacted
        </label>
        <button type="submit" className="triage-wide" disabled={loading}>{loading ? "Triaging…" : "Triage lead"}</button>
      </form>
      {error && <p role="alert">{error}</p>}
      {result && (
        <div aria-live="polite">
          <h3>{STATUS_LABEL[result.status]} · score {result.score}/100</h3>
          {result.human_review_reasons.length > 0 && (
            <ul>{result.human_review_reasons.map((reason) => <li key={reason}>{reason}</li>)}</ul>
          )}
          <table className="triage-table">
            <thead><tr><th>Criterion</th><th>Points</th><th>Evidence</th></tr></thead>
            <tbody>
              {result.score_breakdown.map((line) => (
                <tr key={line.criterion}><td>{line.criterion}</td><td>{line.points}/{line.max_points}</td><td>{line.evidence}</td></tr>
              ))}
            </tbody>
          </table>
          {result.draft_reply && (
            <>
              <h3>Draft reply (unsent)</h3>
              <pre className="triage-draft">{result.draft_reply}</pre>
            </>
          )}
          <ul>{result.limitations.map((item) => <li key={item}>{item}</li>)}</ul>
        </div>
      )}
    </section>
  );
}
