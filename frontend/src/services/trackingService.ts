import axios from "axios";

const API_BASE = "/api/v1";
const CITIZEN_TOKEN_KEY = "citizen_access_token";
const CITIZEN_USER_KEY = "citizen_user_data";

export interface ITimelineEvent {
  id: number;
  application_id: number;
  event_type: string;
  previous_status?: string | null;
  new_status?: string | null;
  source: string;
  verification_level: string;
  event_timestamp: string;
  actor: string;
  notes?: string | null;
  evidence_reference?: string | null;
}

export interface IReminder {
  id: number;
  application_id: number;
  action_type: string;
  title: string;
  description?: string | null;
  due_date: string;
  is_completed: boolean;
  reminder_channel: string;
  created_at?: string;
}

export interface ITrackedApplication {
  id: number;
  user_id: number;
  scheme_id: number;
  scheme_title: string;
  scheme_type: string;
  department?: string | null;
  category?: string | null;
  official_application_url?: string | null;
  official_information_url?: string | null;
  external_reference_number?: string | null;
  status: string;
  verification_level: string;
  tracking_method: string;
  initiated_at: string;
  user_reported_submission_date?: string | null;
  verified_submission_date?: string | null;
  last_provider_status?: string | null;
  last_synchronized_at?: string | null;
  next_action?: string | null;
  next_action_deadline?: string | null;
  user_notes?: string | null;
  created_at?: string;
  updated_at?: string;
  timeline_events: ITimelineEvent[];
  reminders: IReminder[];
}

export interface ITrackingSummary {
  total_tracked: number;
  not_started: number;
  in_progress: number;
  submitted: number;
  under_review: number;
  additional_info_required: number;
  documents_pending: number;
  approved: number;
  rejected: number;
  disbursed_or_benefit_received: number;
  action_required: number;
  upcoming_deadlines_count: number;
}

export interface IAssistantResponse {
  answer: string;
  context_summary: string;
  evidence_sources: string[];
  suggested_next_steps: string[];
  verification_advisory: string;
}

export interface IProviderCapability {
  id: number;
  provider_code: string;
  provider_name: string;
  supported_methods: string[];
  official_portal_url: string;
  documentation_url?: string | null;
  is_active: boolean;
  polling_interval_minutes: number;
  last_sync_at?: string | null;
}

export interface ICitizenUser {
  id: number;
  email: string;
  full_name: string;
  phone?: string | null;
  state?: string | null;
  district?: string | null;
}

export const trackingService = {
  // Citizen Token Management
  getToken(): string | null {
    return localStorage.getItem(CITIZEN_TOKEN_KEY);
  },
  setToken(token: string) {
    localStorage.setItem(CITIZEN_TOKEN_KEY, token);
  },
  getUser(): ICitizenUser | null {
    const data = localStorage.getItem(CITIZEN_USER_KEY);
    if (!data) return null;
    try {
      return JSON.parse(data);
    } catch {
      return null;
    }
  },
  setUser(user: ICitizenUser) {
    localStorage.setItem(CITIZEN_USER_KEY, JSON.stringify(user));
  },
  logout() {
    localStorage.removeItem(CITIZEN_TOKEN_KEY);
    localStorage.removeItem(CITIZEN_USER_KEY);
  },
  isAuthenticated(): boolean {
    return !!this.getToken();
  },

  getAuthHeaders() {
    const token = this.getToken();
    return token ? { Authorization: `Bearer ${token}` } : {};
  },

  // Citizen Auth Endpoints
  async register(data: { email: string; password: string; full_name: string; phone?: string; state?: string; district?: string }) {
    const res = await axios.post(`${API_BASE}/auth/register`, data);
    if (res.data.access_token) {
      this.setToken(res.data.access_token);
      this.setUser(res.data.user);
    }
    return res.data;
  },

  async login(data: { email: string; password: string }) {
    const res = await axios.post(`${API_BASE}/auth/citizen/login`, data);
    if (res.data.access_token) {
      this.setToken(res.data.access_token);
      this.setUser(res.data.user);
    }
    return res.data;
  },

  async getProfile(): Promise<ICitizenUser> {
    const res = await axios.get(`${API_BASE}/auth/profile`, { headers: this.getAuthHeaders() });
    this.setUser(res.data);
    return res.data;
  },

  // Tracking Endpoints
  async getApplications(params?: { status?: string; type?: string; search?: string; skip?: number; limit?: number }): Promise<ITrackedApplication[]> {
    const res = await axios.get(`${API_BASE}/tracking/`, {
      headers: this.getAuthHeaders(),
      params,
    });
    return res.data;
  },

  async startTracking(schemeId: number, userNotes?: string): Promise<{ status: string; resumed: boolean; message: string; application: ITrackedApplication }> {
    const res = await axios.post(
      `${API_BASE}/tracking/`,
      { scheme_id: schemeId, user_notes: userNotes },
      { headers: this.getAuthHeaders() }
    );
    return res.data;
  },

  async getSummary(): Promise<ITrackingSummary> {
    const res = await axios.get(`${API_BASE}/tracking/summary`, {
      headers: this.getAuthHeaders(),
    });
    return res.data;
  },

  async getApplication(id: number): Promise<ITrackedApplication> {
    const res = await axios.get(`${API_BASE}/tracking/${id}`, {
      headers: this.getAuthHeaders(),
    });
    return res.data;
  },

  async updateApplication(id: number, data: Partial<ITrackedApplication> & { reason_or_notes?: string }): Promise<ITrackedApplication> {
    const res = await axios.patch(`${API_BASE}/tracking/${id}`, data, {
      headers: this.getAuthHeaders(),
    });
    return res.data;
  },

  async launchPortal(id: number) {
    const res = await axios.post(`${API_BASE}/tracking/${id}/portal-launch`, {}, {
      headers: this.getAuthHeaders(),
    });
    return res.data;
  },

  async getTimeline(id: number): Promise<ITimelineEvent[]> {
    const res = await axios.get(`${API_BASE}/tracking/${id}/timeline`, {
      headers: this.getAuthHeaders(),
    });
    return res.data;
  },

  async addReminder(id: number, data: { action_type: string; title: string; due_date: string; description?: string; reminder_channel?: string }): Promise<IReminder> {
    const res = await axios.post(`${API_BASE}/tracking/${id}/reminders`, data, {
      headers: this.getAuthHeaders(),
    });
    return res.data;
  },

  async completeReminder(appId: number, reminderId: number) {
    const res = await axios.patch(`${API_BASE}/tracking/${appId}/reminders/${reminderId}/complete`, {}, {
      headers: this.getAuthHeaders(),
    });
    return res.data;
  },

  async askAssistant(appId: number, query: string): Promise<IAssistantResponse> {
    const res = await axios.post(
      `${API_BASE}/tracking/${appId}/assistant`,
      { query },
      { headers: this.getAuthHeaders() }
    );
    return res.data;
  },

  async getProviders(): Promise<IProviderCapability[]> {
    const res = await axios.get(`${API_BASE}/tracking/providers`);
    return res.data;
  },

  async getAdminOverview(): Promise<any> {
    const token = localStorage.getItem("admin_access_token") || localStorage.getItem("access_token") || "";
    const res = await axios.get(`${API_BASE}/tracking/admin/overview`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    return res.data;
  },
};
