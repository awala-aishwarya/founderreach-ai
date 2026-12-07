export interface User {
  id: number;
  first_name: string;
  email: string;
  consent_accepted: boolean;
  is_demo: boolean;
  theme: "light" | "dark";
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface ProfileEntry {
  description: string;
}

export interface CandidateProfile {
  id: number;
  user_id: number;
  full_name: string;
  headline: string;
  location: string;
  summary: string;
  education: ProfileEntry[];
  experience: ProfileEntry[];
  projects: ProfileEntry[];
  skills: string[];
  interests: string[];
  target_roles: string[];
  preferred_locations: string[];
  preferred_industries: string[];
  work_mode: string;
  github_url: string;
  linkedin_url: string;
  portfolio_url: string;
  updated_at: string;
}

export interface ProfileStatus {
  completion_percentage: number;
  completed_fields: string[];
  missing_fields: string[];
  has_resume: boolean;
  ready_for_matching: boolean;
}

export interface Startup {
  id: number;
  name: string;
  website: string;
  domain: string;
  description: string;
  industry: string;
  city: string;
  country: string;
  founded_year: number | null;
  funding_stage: string;
  company_size: string;
  technologies: string[];
  tags: string[];
  careers_url: string;
  source_urls: string[];
  selection_reason: string;
}

export interface Founder {
  id: number;
  startup_id: number;
  full_name: string;
  role: string;
  location: string;
  bio: string;
  education: unknown[];
  experience: unknown[];
  skills: string[];
  interests: string[];
  linkedin_url: string;
  professional_url: string;
  email: string | null;
  email_status: string;
  email_confidence: number;
  email_source: string;
  source_urls: string[];
  startup: Startup;
}

export interface PersonalizationEvidence {
  type: string;
  values: string[];
  description: string;
  source_urls: string[];
}

export interface QualityChecks {
  score: number;
  word_count: number;
  subject_length: number;
  checks: Record<string, boolean>;
  warnings: string[];
  ready_for_review: boolean;
  manual_review_required: boolean;
}

export type EmailTone =
  | "professional"
  | "friendly"
  | "concise";

export interface EmailDraft {
  id: number;
  user_id: number;
  founder_id: number;
  subject: string;
  body: string;
  draft_type: string;
  tone: EmailTone;
  status: string;
  personalization_evidence: PersonalizationEvidence[];
  quality_checks: QualityChecks;
  version_history: Record<string, unknown>[];
  version: number;
  approved_at: string | null;
  created_at: string;
}

export type PipelineStage =
  | "contacted"
  | "replied"
  | "meeting_set"
  | "completed"
  | "opportunity";

export interface PipelineRecord {
  id: number;
  founder_id: number;
  founder_name: string;
  founder_role: string;
  startup_name: string;
  startup_industry: string;
  stage: PipelineStage;
  notes: string;
  next_action: string;
  next_action_due: string | null;
  status_history: Record<string, unknown>[];
  created_at: string;
  updated_at: string;
}

export interface DashboardSummary {
  total_tracked: number;
  stage_counts: Record<PipelineStage, number>;
  total_drafts: number;
  pending_drafts: number;
  approved_drafts: number;
  simulated_deliveries: number;
  test_emails_sent: number;
  failed_deliveries: number;
  founder_emails_sent_by_app: number;
  activity: {
    date: string;
    count: number;
  }[];
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page?: number;
  page_size?: number;
  total_pages?: number;
}