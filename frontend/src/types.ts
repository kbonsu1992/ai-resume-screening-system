export interface CandidateResult {
  filename: string;
  score: number;
  recommendation: string;
  strengths: string[];
  gaps: string[];
  summary: string;
}

export interface ScreeningResponse {
  job_title: string | null;
  candidates: CandidateResult[];
  screening_mode: string;
}

export interface KeywordScreenResult {
  filename: string;
  status: "accepted" | "rejected";
  applicant_email: string | null;
  matched_keywords: string[];
  missing_keywords: string[];
  rejection_email_sent: boolean;
  rejection_email_error: string | null;
}

export interface KeywordScreeningResponse {
  job_title: string | null;
  keywords: string[];
  match_mode: string;
  accepted_count: number;
  rejected_count: number;
  results: KeywordScreenResult[];
  email_enabled: boolean;
}

export interface HealthResponse {
  status: string;
  ai_enabled: boolean;
  model: string | null;
  email_enabled: boolean;
}
