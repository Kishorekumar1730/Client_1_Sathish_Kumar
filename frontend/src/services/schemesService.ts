import { apiClient } from "./apiClient";
import type { EligibilityFormData, EnquiryFormData } from "../schemas/forms";

// Types matching the backend responses
export interface SchemeDTO {
  id: string;
  title: string;
  department: string;
  category: string;
  description: string;
  key_benefit: string;
  official_url?: string;
  is_direct_apply: boolean;
  score?: number; // Injected by recommendations
  match_reasons?: string[];
  status?: string;
  benefits?: string[];
  required_documents?: string[];
  source_name?: string;
  source_url?: string;
  last_verified_at?: string;
  official_information_url?: string;
  official_application_url?: string;
  link_status?: "verified" | "info_only" | "redirected" | "broken" | "unverified";
  last_checked_at?: string;
  final_redirect_url?: string;
  verification_notes?: string;
  aliases?: string[];
  jurisdiction?: string;
  source_excerpt?: string;
  type?: string;
  is_active?: boolean;
  max_loan_amount?: number | null;
  state_applicability?: string;
  district_applicability?: string;
  eligibility_rules?: Record<string, any>;

  // Three-Tier Explainable Classification Fields
  eligibility_classification?: string;
  classification_code?: "ELIGIBLE" | "POTENTIALLY_ELIGIBLE" | "NOT_ELIGIBLE";
  criteria_satisfied?: string[];
  criteria_unmet?: string[];
  missing_information?: string[];
  ai_explanation?: string;
  important_restrictions?: string[];
}

export interface RecommendationResponse {
  results: SchemeDTO[];
  total_matches: number;
  eligible_count?: number;
  potentially_eligible_count?: number;
  not_eligible_count?: number;
  assessed_categories?: string[];
  ai_summary?: string;
}

export interface EnquiryResponse {
  enquiry_id: string;
  status: string;
  message: string;
}

export interface LinkAuditSummary {
  total_schemes: number;
  verified: number;
  info_only: number;
  redirected: number;
  broken: number;
  unverified: number;
  direct_apply_active: number;
  last_checked_at?: string;
}

export interface GovernmentSourceDTO {
  source_id: string;
  name: string;
  domain: string;
  base_url: string;
  description: string;
  department_or_ministry: string;
  category: string;
  is_enabled: boolean;
  rate_limit_delay: number;
  allowed_subdomains?: string[];
  notes?: string;
  id?: string;
  source_name?: string;
  is_active?: boolean;
  jurisdiction_tier?: string;
  jurisdiction?: string;
  rate_limit_per_minute?: number;
  verification_cadence?: string;
}

export interface SourceRegistrySummaryDTO {
  total_sources: number;
  active_sources: number;
  approved_domains: string[];
}

export interface ReviewItemDTO {
  item_id: string;
  run_id: string;
  entity_type: string;
  entity_title: string;
  source_url: string;
  reason: string;
  priority: "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";
  evidence?: string;
  status: "PENDING" | "UNDER_REVIEW" | "RESOLVED" | "DISMISSED";
  created_at: string;
  resolved_at?: string;
  resolved_by?: string;
  resolution_notes?: string;
  id?: string;
  scheme_title?: string;
  anomaly_type?: string;
}

export interface DryRunCandidateItem {
  scheme: any;
  validation: any;
  duplicate_check: any;
  information_link_verification?: any;
  application_link_verification?: any;
}

export interface DryRunReportDTO {
  run_id?: string;
  source_url: string;
  fetch_outcome?: any;
  page_title?: string;
  extracted_candidates_count: number;
  candidate_schemes: DryRunCandidateItem[];
  llm_provider_used: string;
  llm_model_used: string;
  warnings: string[];
  errors: string[];
  pipeline_duration_ms: number;
  database_operations_performed: string;
  run_summary?: any;
  status?: string;
  summary?: any;
  candidates?: any[];
}

export interface StagedSchemeDTO {
  id: number;
  run_id: string;
  source_id: string;
  title: string;
  department?: string;
  category: string;
  type: string;
  description: string;
  key_benefit: string;
  benefits?: string[];
  required_documents?: string[];
  official_url?: string;
  official_application_url?: string;
  link_status?: string;
  validation_status: string;
  validation_score: number;
  validation_issues?: Array<{ rule?: string; message?: string; level?: string }>;
  duplicate_status?: string;
  duplicate_score?: number;
  status: "STAGED" | "PROMOTED" | "REJECTED";
  promoted_scheme_id?: number | null;
  promoted_at?: string | null;
  promoted_by?: string | null;
  rejection_reason?: string | null;
  created_at: string;
}

export interface PromotionResponseDTO {
  status: string;
  message: string;
  staged_id: number;
  promoted_scheme_id: number;
  scheme_title: string;
}

export const schemesService = {
  /**
   * Submit a profile to get prioritized scheme recommendations.
   */
  async getRecommendations(profile: EligibilityFormData, signal?: AbortSignal): Promise<RecommendationResponse> {
    return apiClient.post<any, RecommendationResponse>("/recommendations/", profile, { signal });
  },

  /**
   * Fetch a single scheme by ID.
   */
  async getScheme(id: string, signal?: AbortSignal): Promise<SchemeDTO> {
    return apiClient.get<any, SchemeDTO>(`/schemes/${id}`, { signal });
  },

  /**
   * Fetch a single government loan by ID via dedicated loans API.
   */
  async getLoan(id: string, signal?: AbortSignal): Promise<SchemeDTO> {
    return apiClient.get<any, SchemeDTO>(`/loans/${id}`, { signal });
  },

  /**
   * Fetch all active schemes with optional filters.
   */
  async getAllSchemes(params?: { category?: string; type?: string; search?: string; state?: string; link_status?: string; skip?: number; limit?: number }, signal?: AbortSignal): Promise<SchemeDTO[]> {
    const searchParams = new URLSearchParams();
    if (params?.category) searchParams.append("category", params.category);
    if (params?.type) searchParams.append("type", params.type);
    if (params?.search) searchParams.append("search", params.search);
    if (params?.state) searchParams.append("state", params.state);
    if (params?.link_status) searchParams.append("link_status", params.link_status);
    if (params?.skip !== undefined) searchParams.append("skip", String(params.skip));
    if (params?.limit !== undefined) searchParams.append("limit", String(params.limit));
    const queryString = searchParams.toString() ? `?${searchParams.toString()}` : "";
    return apiClient.get<any, SchemeDTO[]>(`/schemes/${queryString}`, { signal });
  },

  /**
   * Fetch all active government loans via dedicated loans API.
   */
  async getAllLoans(params?: { category?: string; search?: string; state?: string; link_status?: string; skip?: number; limit?: number }, signal?: AbortSignal): Promise<SchemeDTO[]> {
    const searchParams = new URLSearchParams();
    if (params?.category) searchParams.append("category", params.category);
    if (params?.search) searchParams.append("search", params.search);
    if (params?.state) searchParams.append("state", params.state);
    if (params?.link_status) searchParams.append("link_status", params.link_status);
    if (params?.skip !== undefined) searchParams.append("skip", String(params.skip));
    if (params?.limit !== undefined) searchParams.append("limit", String(params.limit));
    const queryString = searchParams.toString() ? `?${searchParams.toString()}` : "";
    return apiClient.get<any, SchemeDTO[]>(`/loans/${queryString}`, { signal });
  },

  /**
   * Submit an on-site enquiry.
   */
  async submitEnquiry(enquiry: EnquiryFormData, signal?: AbortSignal): Promise<EnquiryResponse> {
    return apiClient.post<any, EnquiryResponse>("/enquiries/", enquiry, { signal });
  },
  async getCategories(signal?: AbortSignal): Promise<any[]> {
    return apiClient.get<void, any[]>("/categories/", { signal });
  },

  async getAdminSchemes(skip = 0, limit = 50, linkStatus?: string, signal?: AbortSignal): Promise<SchemeDTO[]> {
    const statusParam = linkStatus && linkStatus !== "all" ? `&link_status=${encodeURIComponent(linkStatus)}` : "";
    return apiClient.get<void, SchemeDTO[]>(`/schemes/?include_inactive=true&skip=${skip}&limit=${limit}${statusParam}`, { signal });
  },

  async getLinkAuditSummary(signal?: AbortSignal): Promise<LinkAuditSummary> {
    return apiClient.get<void, LinkAuditSummary>("/schemes/audit/summary", { signal });
  },

  async recheckSchemeLinks(id: string): Promise<SchemeDTO> {
    return apiClient.post<void, SchemeDTO>(`/schemes/${id}/recheck-links`);
  },

  async recheckAllLinks(): Promise<{ status: string; total_audited: number; results: any[] }> {
    return apiClient.post<void, { status: string; total_audited: number; results: any[] }>("/schemes/recheck-all-links");
  },

  async createScheme(data: any): Promise<SchemeDTO> {
    return apiClient.post<any, SchemeDTO>("/schemes/", data);
  },

  async updateScheme(id: string, data: any): Promise<SchemeDTO> {
    return apiClient.put<any, SchemeDTO>(`/schemes/${id}`, data);
  },

  async deactivateScheme(id: string): Promise<SchemeDTO> {
    return apiClient.put<void, SchemeDTO>(`/schemes/${id}/deactivate`);
  },

  async getAdminEnquiries(skip = 0, limit = 50, signal?: AbortSignal): Promise<any[]> {
    return apiClient.get<void, any[]>(`/enquiries/?skip=${skip}&limit=${limit}`, { signal });
  },

  async updateEnquiryStatus(id: string, status: string): Promise<any> {
    return apiClient.put<any, any>(`/enquiries/${id}/status`, { status });
  },

  async getResearchSources(signal?: AbortSignal): Promise<{ status: string; total_sources: number; sources: any[] }> {
    return apiClient.get<void, { status: string; total_sources: number; sources: any[] }>("/schemes/research/sources", { signal });
  },

  async getResearchSummary(signal?: AbortSignal): Promise<any> {
    return apiClient.get<void, any>("/schemes/research/summary", { signal });
  },

  // ----------------------------------------------------
  // Phase 9: AI Agent & Portal Discovery API Client
  // ----------------------------------------------------
  async getAgentSources(signal?: AbortSignal): Promise<GovernmentSourceDTO[]> {
    return apiClient.get<void, GovernmentSourceDTO[]>("/agent/sources", { signal });
  },

  async getAgentSourcesSummary(signal?: AbortSignal): Promise<SourceRegistrySummaryDTO> {
    return apiClient.get<void, SourceRegistrySummaryDTO>("/agent/sources/summary", { signal });
  },

  async toggleAgentSource(sourceId: string, enable: boolean): Promise<any> {
    return apiClient.post<void, any>(`/agent/sources/${sourceId}/toggle?enable=${enable}`);
  },

  async executeAgentDryRun(url: string, forceMock = false): Promise<DryRunReportDTO> {
    return apiClient.post<any, DryRunReportDTO>("/agent/dry-run", {
      url,
      force_mock_llm: forceMock
    });
  },

  async getAgentReviewQueue(status?: string, priority?: string, signal?: AbortSignal): Promise<ReviewItemDTO[]> {
    const params = new URLSearchParams();
    if (status) params.append("status", status);
    if (priority) params.append("priority", priority);
    const qs = params.toString() ? `?${params.toString()}` : "";
    return apiClient.get<void, ReviewItemDTO[]>(`/agent/review-queue${qs}`, { signal });
  },

  async resolveReviewItem(itemId: string, notes?: string): Promise<ReviewItemDTO> {
    const qs = notes ? `?notes=${encodeURIComponent(notes)}` : "";
    return apiClient.post<void, ReviewItemDTO>(`/agent/review-queue/${itemId}/resolve${qs}`);
  },

  async getAgentLatestRun(signal?: AbortSignal): Promise<any> {
    return apiClient.get<void, any>("/agent/runs/latest", { signal });
  },

  async getAgentSchedulerStatus(signal?: AbortSignal): Promise<any> {
    return apiClient.get<void, any>("/agent/scheduler/status", { signal });
  },

  async triggerScheduledJob(sourceId?: string): Promise<any> {
    const qs = sourceId ? `?source_id=${encodeURIComponent(sourceId)}` : "";
    return apiClient.post<void, any>(`/agent/scheduler/trigger${qs}`);
  },

  async getDatabaseContract(signal?: AbortSignal): Promise<any> {
    return apiClient.get<void, any>("/agent/database-contract", { signal });
  },

  // ----------------------------------------------------
  // Phase 9B: Staged Schemes & 24/7 Autonomous Worker
  // ----------------------------------------------------
  async getStagedSchemes(status?: string, limit = 50, offset = 0, signal?: AbortSignal): Promise<StagedSchemeDTO[]> {
    const params = new URLSearchParams();
    if (status && status !== "ALL") params.append("status", status);
    params.append("limit", String(limit));
    params.append("offset", String(offset));
    return apiClient.get<void, StagedSchemeDTO[]>(`/agent/staged?${params.toString()}`, { signal });
  },

  async getStagedScheme(id: number, signal?: AbortSignal): Promise<StagedSchemeDTO> {
    return apiClient.get<void, StagedSchemeDTO>(`/agent/staged/${id}`, { signal });
  },

  async promoteStagedScheme(id: number): Promise<PromotionResponseDTO> {
    return apiClient.post<void, PromotionResponseDTO>(`/agent/staged/${id}/promote`);
  },

  async rejectStagedScheme(id: number, reason?: string): Promise<StagedSchemeDTO> {
    const qs = reason ? `?reason=${encodeURIComponent(reason)}` : "";
    return apiClient.post<void, StagedSchemeDTO>(`/agent/staged/${id}/reject${qs}`);
  },

  async startAutonomousWorker(pollIntervalSeconds = 60): Promise<any> {
    return apiClient.post<void, any>(`/agent/scheduler/worker/start?poll_interval_seconds=${pollIntervalSeconds}`);
  },

  async stopAutonomousWorker(): Promise<any> {
    return apiClient.post<void, any>("/agent/scheduler/worker/stop");
  }
};
