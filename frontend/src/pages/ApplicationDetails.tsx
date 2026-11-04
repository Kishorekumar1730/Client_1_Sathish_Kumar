import { useState, useEffect } from "react";
import { useParams, Link, useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  ExternalLink,
  ShieldCheck,
  Clock,
  AlertTriangle,
  Calendar,
  Send,
  Loader2,
  Bell,
  Sparkles,
  Info,
  CheckSquare,
  Square,
  RefreshCw,
  PlusCircle
} from "lucide-react";
import { Button } from "../components/ui/Button";
import { Badge } from "../components/ui/Badge";
import {
  trackingService,
  type ITrackedApplication,
  type ITimelineEvent,
  type IReminder,
  type IAssistantResponse
} from "../services/trackingService";

const STATUS_CONFIG: Record<string, { label: string; badge: "default" | "success" | "warning" | "error" | "info"; desc: string }> = {
  NOT_STARTED: { label: "Not Started", badge: "default", desc: "Tracking initialized. Official portal has not been accessed yet." },
  IN_PROGRESS: { label: "In Progress", badge: "info", desc: "Application form is being prepared or filled on the portal." },
  SUBMITTED: { label: "Submitted", badge: "info", desc: "Citizen has submitted the application to the administering department." },
  UNDER_REVIEW: { label: "Under Review", badge: "warning", desc: "Department scrutinizing eligibility and submitted documents." },
  VERIFIED_BY_OFFICIAL: { label: "Official Verified", badge: "success", desc: "Preliminary field or departmental verification completed successfully." },
  ADDITIONAL_DOCS_REQUESTED: { label: "Docs Requested", badge: "warning", desc: "Department has requested supplementary documents or clarifications." },
  APPROVED: { label: "Sanctioned / Approved", badge: "success", desc: "Scheme benefit or loan sanction letter formally issued." },
  DISBURSED: { label: "Disbursed / Availed", badge: "success", desc: "Direct benefit transfer credited or loan funds disbursed." },
  REJECTED: { label: "Not Approved", badge: "error", desc: "Application did not meet scheme eligibility or criteria." },
  EXPIRED: { label: "Expired", badge: "default", desc: "Application lapsed due to deadline or inaction." },
};

const VERIFICATION_CONFIG: Record<string, { label: string; trustScore: string; color: string; desc: string }> = {
  OFFICIAL_API_VERIFIED: {
    label: "Official API Verified",
    trustScore: "Tier 1 - Highest Trust",
    color: "bg-emerald-50 text-emerald-800 border-emerald-300",
    desc: "Direct cryptographic verification received from government ministry API endpoint."
  },
  OFFICIAL_WEB_EXTRACTED: {
    label: "Official Web Synchronized",
    trustScore: "Tier 2 - High Trust",
    color: "bg-teal-50 text-teal-800 border-teal-300",
    desc: "Status synchronized directly from official government portal status enquiry page."
  },
  DIRECT_PORTAL_CONFIRMED: {
    label: "Portal Confirmation Verified",
    trustScore: "Tier 3 - Validated",
    color: "bg-cyan-50 text-cyan-800 border-cyan-300",
    desc: "Confirmed through portal application launch audit and redirect receipt."
  },
  DOCUMENT_BACKED: {
    label: "Document Backed",
    trustScore: "Tier 4 - Documented",
    color: "bg-blue-50 text-blue-800 border-blue-300",
    desc: "Validated with official acknowledgement slip or sanction document."
  },
  OFFLINE_SUBMISSION_SLIP_VERIFIED: {
    label: "Submission Slip Verified",
    trustScore: "Tier 5 - Physical Proof",
    color: "bg-indigo-50 text-indigo-800 border-indigo-300",
    desc: "Physical receipt from district welfare office or e-Sevai / CSC center."
  },
  SYSTEM_INFERRED: {
    label: "System Inferred",
    trustScore: "Tier 6 - System Estimate",
    color: "bg-amber-50 text-amber-800 border-amber-300",
    desc: "Inferred based on standard department processing timelines and SLA rules."
  },
  USER_SELF_REPORTED: {
    label: "Citizen Reported",
    trustScore: "Tier 7 - Citizen Reported",
    color: "bg-slate-100 text-slate-700 border-slate-300",
    desc: "Reported directly by citizen. Awaiting official portal synchronization or proof."
  },
  USER_CONFIRMED: {
    label: "User Confirmed",
    trustScore: "Tier 8 - Self Verified",
    color: "bg-slate-100 text-slate-600 border-slate-200",
    desc: "Citizen confirmed receipt of communication or benefit."
  },
};

interface ChatMessage {
  sender: "user" | "assistant";
  text: string;
  sources?: string[];
  nextSteps?: string[];
  advisory?: string;
  timestamp: string;
}

export function ApplicationDetails() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const appId = parseInt(id || "0", 10);

  const [application, setApplication] = useState<ITrackedApplication | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Status Update Modal State
  const [showStatusModal, setShowStatusModal] = useState(false);
  const [selectedStatus, setSelectedStatus] = useState("");
  const [statusReason, setStatusReason] = useState("");
  const [updatingStatus, setUpdatingStatus] = useState(false);

  // Reference Number State
  const [refNumberInput, setRefNumberInput] = useState("");
  const [isEditingRef, setIsEditingRef] = useState(false);
  const [updatingRef, setUpdatingRef] = useState(false);

  // Add Reminder Modal State
  const [showReminderModal, setShowReminderModal] = useState(false);
  const [reminderTitle, setReminderTitle] = useState("");
  const [reminderType, setReminderType] = useState("DOC_SUBMISSION");
  const [reminderDueDate, setReminderDueDate] = useState("");
  const [reminderDesc, setReminderDesc] = useState("");
  const [submittingReminder, setSubmittingReminder] = useState(false);

  // AI Assistant Chat State
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
  const [queryInput, setQueryInput] = useState("");
  const [isQuerying, setIsQuerying] = useState(false);

  const loadData = async () => {
    if (!appId) return;
    try {
      setLoading(true);
      setError(null);
      const app = await trackingService.getApplication(appId);
      setApplication(app);
      setRefNumberInput(app.external_reference_number || "");
      setSelectedStatus(app.status);

      // Initialize AI greeting if empty
      if (chatMessages.length === 0) {
        setChatMessages([
          {
            sender: "assistant",
            text: `Hello! I am your AI Tracking Assistant for **${app.scheme_title}**. I have analyzed the official guidelines, required documents, and your current application status (**${app.status}**). How can I assist you with your application today?`,
            sources: [app.scheme_title, "Official Government Guidelines"],
            nextSteps: [
              app.status === "NOT_STARTED" ? "Click 'Resume Application' to launch the sovereign portal" : "Record your official acknowledgment number",
              "Check list of mandatory verification documents",
              "Set a deadline reminder for upcoming milestones"
            ],
            advisory: "All guidance is evidence-grounded in verified government scheme guidelines. Decisions are made solely by the competent department authority.",
            timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
          }
        ]);
      }
    } catch (err: any) {
      if (err?.response?.status === 401) {
        navigate("/applications");
      } else {
        setError(err?.response?.data?.detail || "Failed to load application tracking details.");
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [appId]);

  // Launch Portal Handler
  const handleLaunchPortal = async () => {
    if (!application) return;
    try {
      const launchData = await trackingService.launchPortal(application.id);
      const targetUrl = launchData.target_portal_url || application.official_application_url || "https://www.myscheme.gov.in";
      window.open(targetUrl, "_blank", "noopener,noreferrer");
      await loadData();
    } catch (err: any) {
      alert(err?.response?.data?.detail || "Could not launch external portal.");
    }
  };

  // Status Update Handler
  const handleUpdateStatus = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!application || !selectedStatus) return;
    if (!statusReason.trim()) {
      alert("Please provide a note or reason for updating your application status.");
      return;
    }

    setUpdatingStatus(true);
    try {
      await trackingService.updateApplication(application.id, {
        status: selectedStatus,
        reason_or_notes: statusReason,
      });
      setShowStatusModal(false);
      setStatusReason("");
      await loadData();
    } catch (err: any) {
      alert(err?.response?.data?.detail || "Failed to update status. Ensure valid state transition.");
    } finally {
      setUpdatingStatus(false);
    }
  };

  // Reference Number Save Handler
  const handleSaveRefNumber = async () => {
    if (!application) return;
    setUpdatingRef(true);
    try {
      await trackingService.updateApplication(application.id, {
        external_reference_number: refNumberInput.trim() || undefined,
        reason_or_notes: "Updated external application reference / acknowledgement number",
      });
      setIsEditingRef(false);
      await loadData();
    } catch (err: any) {
      alert(err?.response?.data?.detail || "Failed to save reference number.");
    } finally {
      setUpdatingRef(false);
    }
  };

  // Add Reminder Handler
  const handleAddReminder = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!application || !reminderTitle.trim() || !reminderDueDate) {
      alert("Please provide a title and due date.");
      return;
    }

    setSubmittingReminder(true);
    try {
      await trackingService.addReminder(application.id, {
        title: reminderTitle,
        action_type: reminderType,
        due_date: new Date(reminderDueDate).toISOString(),
        description: reminderDesc.trim() || undefined,
      });
      setShowReminderModal(false);
      setReminderTitle("");
      setReminderDueDate("");
      setReminderDesc("");
      await loadData();
    } catch (err: any) {
      alert(err?.response?.data?.detail || "Failed to schedule reminder.");
    } finally {
      setSubmittingReminder(false);
    }
  };

  // Complete Reminder Handler
  const handleToggleReminder = async (reminder: IReminder) => {
    if (!application || reminder.is_completed) return;
    try {
      await trackingService.completeReminder(application.id, reminder.id);
      await loadData();
    } catch (err: any) {
      alert(err?.response?.data?.detail || "Failed to complete reminder.");
    }
  };

  // AI Assistant Ask Handler
  const handleAskAssistant = async (queryText?: string) => {
    const text = queryText || queryInput;
    if (!text.trim() || !application) return;

    const userMsg: ChatMessage = {
      sender: "user",
      text: text.trim(),
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setChatMessages((prev) => [...prev, userMsg]);
    if (!queryText) setQueryInput("");
    setIsQuerying(true);

    try {
      const response: IAssistantResponse = await trackingService.askAssistant(application.id, userMsg.text);
      const assistantMsg: ChatMessage = {
        sender: "assistant",
        text: response.answer,
        sources: response.evidence_sources,
        nextSteps: response.suggested_next_steps,
        advisory: response.verification_advisory,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setChatMessages((prev) => [...prev, assistantMsg]);
    } catch (err: any) {
      setChatMessages((prev) => [
        ...prev,
        {
          sender: "assistant",
          text: "I encountered a problem querying the government knowledge base. Please try asking again shortly.",
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ]);
    } finally {
      setIsQuerying(false);
    }
  };

  if (loading) {
    return (
      <div className="gov-container py-20 flex flex-col items-center justify-center text-slate-500">
        <Loader2 className="w-10 h-10 animate-spin mb-4 text-emerald-600" />
        <p className="text-sm font-medium">Loading application tracking dossier...</p>
      </div>
    );
  }

  if (error || !application) {
    return (
      <div className="gov-container py-16 max-w-xl mx-auto text-center space-y-4">
        <div className="w-16 h-16 bg-rose-50 text-rose-600 rounded-full flex items-center justify-center mx-auto">
          <AlertTriangle className="w-8 h-8" />
        </div>
        <h2 className="text-xl font-bold text-slate-900">Application Not Found</h2>
        <p className="text-sm text-slate-600">{error || "You do not have permission to view this application or it does not exist."}</p>
        <Button onClick={() => navigate("/applications")} variant="outline" className="mt-4">
          <ArrowLeft className="w-4 h-4 mr-2" /> Back to Applications Dashboard
        </Button>
      </div>
    );
  }

  const statusInfo = STATUS_CONFIG[application.status] || {
    label: application.status,
    badge: "neutral" as const,
    desc: "Application status recorded."
  };

  const verifInfo = VERIFICATION_CONFIG[application.verification_level] || {
    label: application.verification_level,
    trustScore: "Unclassified",
    color: "bg-slate-100 text-slate-700 border-slate-200",
    desc: "Verification tier assigned to application."
  };

  return (
    <div className="gov-container py-8 max-w-7xl space-y-6">
      {/* Top Breadcrumb & Actions */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div className="flex items-center gap-3">
          <Link
            to="/applications"
            className="p-2 text-slate-500 hover:text-slate-800 hover:bg-slate-100 rounded-lg transition-colors"
            title="Back to My Applications"
          >
            <ArrowLeft className="w-5 h-5" />
          </Link>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs font-semibold uppercase tracking-wider text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                {application.scheme_type === "LOAN" ? "Government Loan" : "Welfare Scheme"}
              </span>
              <span className="text-xs text-slate-400">•</span>
              <span className="text-xs text-slate-500">
                Tracked since {new Date(application.initiated_at).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })}
              </span>
            </div>
            <h1 className="text-xl sm:text-2xl font-bold text-slate-900 mt-1">
              {application.scheme_title}
            </h1>
          </div>
        </div>

        <div className="flex items-center gap-2 self-start sm:self-auto">
          <Button
            variant="outline"
            size="sm"
            onClick={loadData}
            className="flex items-center gap-1.5 text-slate-600"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            Refresh
          </Button>

          <Button
            variant="primary"
            size="sm"
            onClick={handleLaunchPortal}
            className="bg-emerald-600 hover:bg-emerald-700 text-white flex items-center gap-1.5 shadow-sm"
          >
            <ExternalLink className="w-4 h-4" />
            Open Sovereign Portal
          </Button>
        </div>
      </div>

      {/* Main Grid: 8 Cols (Details & Timeline) + 4 Cols (Assistant & Reminders) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Column (8 cols): Status Card, Reference Management, Timeline */}
        <div className="lg:col-span-8 space-y-6">
          
          {/* Status & Trust Overview Card */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-6 space-y-5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-100">
              <div>
                <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block">Current Application Lifecycle State</span>
                <div className="flex items-center gap-3 mt-1.5">
                  <Badge variant={statusInfo.badge} className="text-sm px-3 py-1 font-bold">
                    {statusInfo.label}
                  </Badge>
                  <button
                    onClick={() => setShowStatusModal(true)}
                    className="text-xs font-medium text-emerald-700 hover:text-emerald-800 underline underline-offset-2"
                  >
                    Change Status
                  </button>
                </div>
                <p className="text-xs text-slate-600 mt-1 leading-relaxed">
                  {statusInfo.desc}
                </p>
              </div>

              {/* Verification Tier Pill */}
              <div className={`p-3 rounded-lg border text-xs max-w-xs ${verifInfo.color}`}>
                <div className="flex items-center gap-1.5 font-bold">
                  <ShieldCheck className="w-4 h-4 shrink-0" />
                  <span>{verifInfo.label}</span>
                </div>
                <div className="text-[11px] font-medium opacity-90 mt-0.5">{verifInfo.trustScore}</div>
                <p className="text-[11px] mt-1 leading-normal opacity-85">{verifInfo.desc}</p>
              </div>
            </div>

            {/* Reference Number & Mode Bar */}
            <div className="bg-slate-50/80 rounded-lg p-4 border border-slate-200/70 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="space-y-1">
                <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Official Application Reference Number</span>
                {isEditingRef ? (
                  <div className="flex items-center gap-2 mt-1">
                    <input
                      type="text"
                      value={refNumberInput}
                      onChange={(e) => setRefNumberInput(e.target.value)}
                      placeholder="e.g. TN/2026/SCHEME/109283"
                      className="px-3 py-1.5 text-xs font-mono border border-slate-300 rounded bg-white text-slate-900 focus:outline-none focus:ring-2 focus:ring-emerald-500 w-64"
                    />
                    <Button
                      size="sm"
                      onClick={handleSaveRefNumber}
                      disabled={updatingRef}
                      className="h-8 text-xs bg-emerald-600 text-white hover:bg-emerald-700"
                    >
                      {updatingRef ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : "Save"}
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => {
                        setRefNumberInput(application.external_reference_number || "");
                        setIsEditingRef(false);
                      }}
                      className="h-8 text-xs text-slate-500"
                    >
                      Cancel
                    </Button>
                  </div>
                ) : (
                  <div className="flex items-center gap-2">
                    {application.external_reference_number ? (
                      <span className="font-mono font-bold text-slate-900 text-sm bg-white px-2.5 py-1 rounded border border-slate-200">
                        {application.external_reference_number}
                      </span>
                    ) : (
                      <span className="text-xs text-slate-400 italic">
                        Not recorded yet. Enter your portal acknowledgement number once submitted.
                      </span>
                    )}
                    <button
                      onClick={() => setIsEditingRef(true)}
                      className="text-xs text-emerald-700 hover:text-emerald-800 font-semibold underline underline-offset-2 ml-1"
                    >
                      {application.external_reference_number ? "Edit" : "+ Add Reference"}
                    </button>
                  </div>
                )}
              </div>

              <div className="text-xs text-slate-600 space-y-1 sm:text-right border-t sm:border-t-0 pt-2 sm:pt-0 border-slate-200">
                <div><span className="font-semibold text-slate-700">Department:</span> {application.department || "Administering Authority"}</div>
                <div><span className="font-semibold text-slate-700">Tracking Method:</span> {application.tracking_method}</div>
              </div>
            </div>

            {/* Return Guidance & External Sovereignty Callout */}
            <div className="flex items-start gap-3 p-3 bg-blue-50/60 border border-blue-200/70 rounded-lg text-xs text-blue-900">
              <Info className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
              <div className="leading-relaxed">
                <span className="font-semibold">Sovereign Portal Guidance:</span> Official authentication, Aadhaar OTP e-KYC, and payment or fund transfers occur exclusively on the government authority portal. When you complete your action on the portal, copy your reference number and return here to update your tracking timeline.
              </div>
            </div>
          </div>

          {/* Timeline & Audit Log Card */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-6 space-y-5">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
                  <Clock className="w-4 h-4 text-emerald-600" />
                  Application Audit Timeline
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">Append-only lifecycle log with verification provenance</p>
              </div>
              <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-2.5 py-1 rounded-full">
                {application.timeline_events.length} Event{application.timeline_events.length === 1 ? "" : "s"}
              </span>
            </div>

            {/* Vertical Timeline */}
            <div className="relative pl-6 space-y-6 before:absolute before:left-2.5 before:top-3 before:bottom-3 before:w-0.5 before:bg-slate-200">
              {application.timeline_events.map((evt: ITimelineEvent) => {
                const isInitial = evt.event_type === "TRACKING_STARTED";
                const isLaunch = evt.event_type === "PORTAL_LAUNCHED";
                const isStatus = evt.event_type === "STATUS_CHANGED";

                return (
                  <div key={evt.id} className="relative group">
                    {/* Circle Node */}
                    <div
                      className={`absolute -left-6 top-1 w-5 h-5 rounded-full border-2 bg-white flex items-center justify-center ${
                        isInitial
                          ? "border-emerald-500 text-emerald-600"
                          : isLaunch
                          ? "border-blue-500 text-blue-600"
                          : isStatus
                          ? "border-purple-500 text-purple-600"
                          : "border-slate-400 text-slate-500"
                      }`}
                    >
                      <div className="w-2 h-2 rounded-full bg-current" />
                    </div>

                    <div className="bg-slate-50/70 hover:bg-slate-50 transition-colors p-3.5 rounded-lg border border-slate-200/80 space-y-1.5">
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="text-xs font-bold text-slate-900">
                            {evt.event_type.replace(/_/g, " ")}
                          </span>
                          {evt.new_status && (
                            <span className="text-[11px] bg-slate-200 text-slate-800 font-semibold px-2 py-0.5 rounded">
                              {evt.previous_status ? `${evt.previous_status} → ` : ""}{evt.new_status}
                            </span>
                          )}
                          <span className="text-[10px] font-medium text-slate-500 bg-white px-2 py-0.5 rounded border border-slate-200">
                            by {evt.actor}
                          </span>
                        </div>

                        <span className="text-[11px] text-slate-400">
                          {new Date(evt.event_timestamp).toLocaleString("en-IN", {
                            day: "numeric",
                            month: "short",
                            year: "numeric",
                            hour: "2-digit",
                            minute: "2-digit"
                          })}
                        </span>
                      </div>

                      {evt.notes && (
                        <p className="text-xs text-slate-700 leading-relaxed">
                          {evt.notes}
                        </p>
                      )}

                      <div className="flex items-center gap-3 text-[11px] text-slate-500 pt-1">
                        <span className="flex items-center gap-1 font-medium text-slate-600">
                          <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
                          {evt.verification_level}
                        </span>
                        {evt.evidence_reference && (
                          <span className="truncate max-w-xs text-slate-400 font-mono text-[10px]">
                            Ref: {evt.evidence_reference}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Right Column (4 cols): AI Tracking Assistant & Reminders */}
        <div className="lg:col-span-4 space-y-6">

          {/* AI Tracking Assistant Card */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-xs flex flex-col h-[520px]">
            <div className="p-4 border-b border-slate-100 bg-gradient-to-r from-emerald-700 to-teal-800 text-white rounded-t-xl flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <div className="w-8 h-8 rounded-lg bg-white/10 flex items-center justify-center border border-white/20">
                  <Sparkles className="w-4 h-4 text-emerald-200" />
                </div>
                <div>
                  <h3 className="text-sm font-bold leading-tight">AI Tracking Assistant</h3>
                  <p className="text-[10px] text-emerald-200 leading-none mt-0.5">Evidence-grounded scheme guidance</p>
                </div>
              </div>
              <span className="text-[10px] bg-white/20 px-2 py-0.5 rounded-full font-semibold">
                Grounded
              </span>
            </div>

            {/* Chat Messages Scrollable Area */}
            <div className="flex-1 overflow-y-auto p-4 space-y-3 text-xs">
              {chatMessages.map((msg, idx) => (
                <div
                  key={idx}
                  className={`flex flex-col ${msg.sender === "user" ? "items-end" : "items-start"}`}
                >
                  <div
                    className={`max-w-[90%] rounded-xl p-3 leading-relaxed shadow-2xs ${
                      msg.sender === "user"
                        ? "bg-emerald-600 text-white rounded-br-none"
                        : "bg-slate-100 text-slate-800 rounded-bl-none border border-slate-200/60"
                    }`}
                  >
                    <div className="whitespace-pre-line">{msg.text}</div>

                    {/* AI Structured Additions */}
                    {msg.sender === "assistant" && msg.nextSteps && msg.nextSteps.length > 0 && (
                      <div className="mt-2.5 pt-2 border-t border-slate-200 space-y-1">
                        <span className="font-bold text-[11px] text-slate-700 block">Suggested Actions:</span>
                        <ul className="list-disc pl-4 space-y-0.5 text-[11px] text-slate-600">
                          {msg.nextSteps.map((step, sIdx) => (
                            <li key={sIdx}>{step}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {msg.sender === "assistant" && msg.advisory && (
                      <div className="mt-2 p-1.5 bg-amber-50 rounded border border-amber-200 text-[10px] text-amber-800">
                        {msg.advisory}
                      </div>
                    )}
                  </div>
                  <span className="text-[9px] text-slate-400 mt-0.5 px-1">{msg.timestamp}</span>
                </div>
              ))}

              {isQuerying && (
                <div className="flex items-center gap-2 text-slate-500 text-xs italic p-2 bg-slate-50 rounded-lg w-fit">
                  <Loader2 className="w-3.5 h-3.5 animate-spin text-emerald-600" />
                  Analyzing official scheme guidelines & status...
                </div>
              )}
            </div>

            {/* Quick Prompt Pills */}
            <div className="px-3 py-2 bg-slate-50 border-t border-slate-100 flex items-center gap-1.5 overflow-x-auto text-[11px] no-scrollbar">
              <button
                onClick={() => handleAskAssistant("What documents are required for this scheme?")}
                className="whitespace-nowrap px-2.5 py-1 bg-white border border-slate-200 hover:border-emerald-500 rounded-full text-slate-700 font-medium transition-colors"
              >
                Required Documents?
              </button>
              <button
                onClick={() => handleAskAssistant("What are my exact next steps?")}
                className="whitespace-nowrap px-2.5 py-1 bg-white border border-slate-200 hover:border-emerald-500 rounded-full text-slate-700 font-medium transition-colors"
              >
                Next Steps?
              </button>
              <button
                onClick={() => handleAskAssistant("How do I verify my application status?")}
                className="whitespace-nowrap px-2.5 py-1 bg-white border border-slate-200 hover:border-emerald-500 rounded-full text-slate-700 font-medium transition-colors"
              >
                How to verify?
              </button>
            </div>

            {/* Chat Input */}
            <div className="p-3 border-t border-slate-200 flex items-center gap-2 bg-white rounded-b-xl">
              <input
                type="text"
                value={queryInput}
                onChange={(e) => setQueryInput(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && handleAskAssistant()}
                placeholder="Ask about documents, status, or appeals..."
                disabled={isQuerying}
                className="flex-1 text-xs px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
              <Button
                size="sm"
                onClick={() => handleAskAssistant()}
                disabled={isQuerying || !queryInput.trim()}
                className="h-8 px-3 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg"
              >
                <Send className="w-3.5 h-3.5" />
              </Button>
            </div>
          </div>

          {/* Reminders & Action Items Card */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-xs p-5 space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
                  <Bell className="w-4 h-4 text-emerald-600" />
                  Action Items & Reminders
                </h3>
                <p className="text-[11px] text-slate-500 mt-0.5">Stay on top of deadlines & required submissions</p>
              </div>
              <Button
                size="sm"
                variant="outline"
                onClick={() => setShowReminderModal(true)}
                className="h-7 text-xs flex items-center gap-1 text-emerald-700 border-emerald-300 hover:bg-emerald-50"
              >
                <PlusCircle className="w-3.5 h-3.5" />
                Add
              </Button>
            </div>

            {application.reminders.length === 0 ? (
              <div className="text-center py-6 border border-dashed border-slate-200 rounded-lg p-4">
                <Calendar className="w-6 h-6 text-slate-400 mx-auto mb-2" />
                <p className="text-xs text-slate-600 font-medium">No pending reminders</p>
                <p className="text-[11px] text-slate-400 mt-0.5">Add a reminder for document submission or status checks.</p>
              </div>
            ) : (
              <div className="space-y-2.5">
                {application.reminders.map((rem: IReminder) => {
                  const isOverdue = !rem.is_completed && new Date(rem.due_date) < new Date();
                  return (
                    <div
                      key={rem.id}
                      className={`p-3 rounded-lg border transition-colors flex items-start justify-between gap-3 ${
                        rem.is_completed
                          ? "bg-slate-50/70 border-slate-200 text-slate-400"
                          : isOverdue
                          ? "bg-rose-50/70 border-rose-200 text-rose-900"
                          : "bg-white border-slate-200 text-slate-800 shadow-2xs"
                      }`}
                    >
                      <button
                        onClick={() => handleToggleReminder(rem)}
                        disabled={rem.is_completed}
                        className="mt-0.5 text-slate-500 hover:text-emerald-600 transition-colors"
                      >
                        {rem.is_completed ? (
                          <CheckSquare className="w-4 h-4 text-emerald-600" />
                        ) : (
                          <Square className="w-4 h-4" />
                        )}
                      </button>

                      <div className="flex-1 text-xs">
                        <div className={`font-semibold ${rem.is_completed ? "line-through text-slate-400" : "text-slate-900"}`}>
                          {rem.title}
                        </div>
                        {rem.description && (
                          <p className="text-[11px] text-slate-500 mt-0.5">{rem.description}</p>
                        )}
                        <div className="flex items-center gap-2 mt-1 text-[10px]">
                          <span className={`font-medium ${isOverdue ? "text-rose-600 font-bold" : "text-slate-500"}`}>
                            Due: {new Date(rem.due_date).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })}
                          </span>
                          <span className="text-slate-300">•</span>
                          <span className="bg-slate-100 text-slate-600 px-1.5 py-0.2 rounded font-mono">
                            {rem.action_type}
                          </span>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* Official Verification & Sovereignty Guarantee */}
          <div className="p-4 bg-slate-50 rounded-xl border border-slate-200 space-y-2 text-xs text-slate-600">
            <div className="flex items-center gap-2 font-bold text-slate-900">
              <ShieldCheck className="w-4 h-4 text-emerald-600" />
              Zero-Interference Guarantee
            </div>
            <p className="leading-relaxed text-[11px]">
              GovSchemes acts strictly as an assisted tracking platform. We never mediate, submit, or charge for Indian welfare or loan applications. You remain the sovereign applicant on all official ministry portals.
            </p>
          </div>

        </div>

      </div>

      {/* Status Update Modal */}
      {showStatusModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-xs p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6 space-y-4 border border-slate-200">
            <h3 className="text-base font-bold text-slate-900">Update Application Status</h3>
            <p className="text-xs text-slate-600">
              Select the new status reflecting your progress on the official government portal.
            </p>

            <form onSubmit={handleUpdateStatus} className="space-y-4 text-xs">
              <div>
                <label className="font-semibold text-slate-700 block mb-1">New Lifecycle State</label>
                <select
                  value={selectedStatus}
                  onChange={(e) => setSelectedStatus(e.target.value)}
                  className="w-full p-2 border border-slate-300 rounded-lg text-xs bg-white text-slate-900 focus:ring-2 focus:ring-emerald-500"
                >
                  <option value="NOT_STARTED">Not Started</option>
                  <option value="IN_PROGRESS">In Progress (Form filling / drafting)</option>
                  <option value="SUBMITTED">Submitted (Acknowledgement received)</option>
                  <option value="UNDER_REVIEW">Under Review (Scrutiny by department)</option>
                  <option value="VERIFIED_BY_OFFICIAL">Verified by Official (Field audit passed)</option>
                  <option value="ADDITIONAL_DOCS_REQUESTED">Additional Documents Requested</option>
                  <option value="APPROVED">Approved / Sanctioned</option>
                  <option value="DISBURSED">Disbursed / Benefit Received</option>
                  <option value="REJECTED">Rejected / Closed</option>
                </select>
              </div>

              <div>
                <label className="font-semibold text-slate-700 block mb-1">
                  Reason or Progress Note <span className="text-rose-500">*</span>
                </label>
                <textarea
                  value={statusReason}
                  onChange={(e) => setStatusReason(e.target.value)}
                  placeholder="e.g. Uploaded revised income certificate as requested by the officer."
                  rows={3}
                  required
                  className="w-full p-2.5 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowStatusModal(false)}
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  size="sm"
                  disabled={updatingStatus}
                  className="bg-emerald-600 hover:bg-emerald-700 text-white"
                >
                  {updatingStatus ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : "Save Status"}
                </Button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Add Reminder Modal */}
      {showReminderModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-xs p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6 space-y-4 border border-slate-200">
            <h3 className="text-base font-bold text-slate-900">Schedule Application Reminder</h3>
            <p className="text-xs text-slate-600">
              Set deadlines for document submissions, portal checks, or physical visits.
            </p>

            <form onSubmit={handleAddReminder} className="space-y-3.5 text-xs">
              <div>
                <label className="font-semibold text-slate-700 block mb-1">Reminder Title <span className="text-rose-500">*</span></label>
                <input
                  type="text"
                  value={reminderTitle}
                  onChange={(e) => setReminderTitle(e.target.value)}
                  placeholder="e.g. Check DBT portal for disbursement confirmation"
                  required
                  className="w-full p-2 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="font-semibold text-slate-700 block mb-1">Action Type</label>
                  <select
                    value={reminderType}
                    onChange={(e) => setReminderType(e.target.value)}
                    className="w-full p-2 border border-slate-300 rounded-lg text-xs bg-white focus:ring-2 focus:ring-emerald-500"
                  >
                    <option value="DOC_SUBMISSION">Document Submission</option>
                    <option value="STATUS_CHECK">Status Check</option>
                    <option value="OFFICE_VISIT">Office / Branch Visit</option>
                    <option value="APPEAL_DEADLINE">Appeal / Rectification</option>
                  </select>
                </div>

                <div>
                  <label className="font-semibold text-slate-700 block mb-1">Due Date <span className="text-rose-500">*</span></label>
                  <input
                    type="date"
                    value={reminderDueDate}
                    onChange={(e) => setReminderDueDate(e.target.value)}
                    required
                    className="w-full p-2 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-emerald-500"
                  />
                </div>
              </div>

              <div>
                <label className="font-semibold text-slate-700 block mb-1">Optional Notes</label>
                <textarea
                  value={reminderDesc}
                  onChange={(e) => setReminderDesc(e.target.value)}
                  placeholder="e.g. Take physical copy of Aadhaar and ration card."
                  rows={2}
                  className="w-full p-2 border border-slate-300 rounded-lg text-xs focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowReminderModal(false)}
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  size="sm"
                  disabled={submittingReminder}
                  className="bg-emerald-600 hover:bg-emerald-700 text-white"
                >
                  {submittingReminder ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : "Schedule Reminder"}
                </Button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
}
