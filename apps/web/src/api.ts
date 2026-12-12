import type { DemoLead, InboundLead, LeadTriage } from "./types";

const API_BASE_URL = "http://127.0.0.1:8000";

function isDemoLead(value: unknown): value is DemoLead {
  if (typeof value !== "object" || value === null) {
    return false;
  }

  const candidate = value as Record<string, unknown>;
  return (
    typeof candidate.demo_id === "string" &&
    typeof candidate.lead_summary === "string" &&
    typeof candidate.qualification === "string" &&
    typeof candidate.draft_reply === "string" &&
    Array.isArray(candidate.limitations) &&
    candidate.limitations.every((item: unknown) => typeof item === "string")
  );
}

export async function fetchSyntheticLead(): Promise<DemoLead> {
  const response = await fetch(`${API_BASE_URL}/api/v1/demo-lead`);

  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    throw new Error("The API returned an invalid response.");
  }

  if (!response.ok) {
    throw new Error("The synthetic lead example could not be loaded.");
  }
  if (!isDemoLead(payload)) {
    throw new Error("The API response did not match the expected lead format.");
  }

  return payload;
}

export async function triageLead(lead: InboundLead): Promise<LeadTriage> {
  const response = await fetch(`${API_BASE_URL}/api/v1/lead-triage`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ lead }),
  });
  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = typeof payload === "object" && payload !== null ? (payload as { detail?: unknown }).detail : null;
    throw new Error(
      Array.isArray(detail)
        ? detail.map((item) => (typeof item === "object" && item && "msg" in item ? String(item.msg) : "Invalid input.")).join(" ")
        : "The lead could not be triaged."
    );
  }
  return payload as LeadTriage;
}
