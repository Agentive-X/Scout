import { useState } from "react";
import { LeadTriagePanel } from "./LeadTriagePanel";
import { fetchSyntheticLead } from "./api";
import type { DemoLead } from "./types";

export default function App() {
  const [lead, setLead] = useState<DemoLead | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  async function loadLead() {
    setError(null);
    setLead(null);
    setIsLoading(true);
    try {
      setLead(await fetchSyntheticLead());
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "The synthetic lead example could not be loaded.",
      );
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <main className="page-shell">
      <header className="hero">
        <p className="eyebrow">AGENTIVEX · SCOUT</p>
        <h1>Respond thoughtfully. Keep a person in control.</h1>
        <p className="hero-copy">
          This prototype previews a fixed fictional inbound scenario and an
          unpublished reply. It does not research accounts or contact anyone.
        </p>
      </header>

      <aside className="safety-notice" role="note">
        <strong>Synthetic demo only.</strong> No contact details or customer
        data are included. Nothing is sent, booked, or synchronized. Consent,
        opt-outs, and sending limits must be respected in any future workflow.
      </aside>

      <section className="demo-panel" aria-labelledby="demo-title">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">LOCAL PROTOTYPE</p>
            <h2 id="demo-title">Preview an inbound response</h2>
            <p>
              The API returns one fixed example. There are no lead forms,
              customer lists, AI services, email tools, or CRM/calendar
              connections.
            </p>
          </div>
          <span className="draft-badge">DRAFT ONLY</span>
        </div>
        <button
          className="button-primary"
          type="button"
          onClick={loadLead}
          disabled={isLoading}
        >
          {isLoading ? "Loading example..." : "Load synthetic lead"}
        </button>
      </section>

      {error && (
        <p className="error-message" role="alert">
          {error}
        </p>
      )}

      {lead && (
        <section
          className="lead-preview"
          aria-labelledby="lead-title"
          aria-live="polite"
        >
          <div className="lead-heading">
            <div>
              <p className="eyebrow">{lead.demo_id}</p>
              <h2 id="lead-title">Fictional inbound inquiry</h2>
            </div>
            <span className="draft-badge">UNSENT</span>
          </div>
          <article className="lead-section">
            <h3>Scenario</h3>
            <p>{lead.lead_summary}</p>
          </article>
          <article className="lead-section">
            <h3>Qualification</h3>
            <p>{lead.qualification}</p>
          </article>
          <article className="reply-card">
            <h3>Unsent reply draft</h3>
            <p>{lead.draft_reply}</p>
          </article>
          <h3>Limitations</h3>
          <ul className="limitations">
            {lead.limitations.map((limitation) => (
              <li key={limitation}>{limitation}</li>
            ))}
          </ul>
        </section>
      )}

      <footer>
        <p>
          No external actions are available. Any future outreach requires
          approved consent, opt-out, sending-limit, handoff, and channel
          policies.
        </p>
      </footer>
      <LeadTriagePanel />
    </main>
  );
}
