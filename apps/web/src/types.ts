export interface DemoLead {
  demo_id: string;
  lead_summary: string;
  qualification: string;
  draft_reply: string;
  limitations: string[];
}

export type CompanySize = "1-10" | "11-50" | "51-200" | "201-1000" | "1000+" | "unknown";

export interface InboundLead {
  name: string;
  email: string;
  company: string;
  role: string;
  company_size: CompanySize;
  country: string;
  message: string;
  consent_to_contact: boolean;
}

export interface LeadTriage {
  status: "do_not_contact" | "human_handoff" | "qualified" | "nurture";
  contact_allowed: boolean;
  score: number;
  score_breakdown: { criterion: string; points: number; max_points: number; evidence: string }[];
  human_review_reasons: string[];
  draft_reply: string | null;
  limitations: string[];
}
