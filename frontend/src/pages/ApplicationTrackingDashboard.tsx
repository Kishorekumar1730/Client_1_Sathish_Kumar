import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import {
  FileCheck2,
  AlertCircle,
  ExternalLink,
  Search,
  Filter,
  Calendar,
  Building2,
  ArrowRight,
  Shield,
  Layers,
  PlusCircle,
  HelpCircle
} from "lucide-react";
import { Button } from "../components/ui/Button";
import { Badge } from "../components/ui/Badge";
import { trackingService, type ITrackedApplication, type ITrackingSummary } from "../services/trackingService";
import { CitizenAuthModal } from "../components/auth/CitizenAuthModal";

export function ApplicationTrackingDashboard() {
  const navigate = useNavigate();
  const [applications, setApplications] = useState<ITrackedApplication[]>([]);
  const [summary, setSummary] = useState<ITrackingSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>("ALL");
  const [typeFilter, setTypeFilter] = useState<string>("ALL");
  const [searchQuery, setSearchQuery] = useState("");
  const [showAuthModal, setShowAuthModal] = useState(false);
  const isAuthenticated = trackingService.isAuthenticated();

  const fetchDashboardData = async () => {
    if (!trackingService.isAuthenticated()) {
      setLoading(false);
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const [appsData, summaryData] = await Promise.all([
        trackingService.getApplications(),
        trackingService.getSummary(),
      ]);
      setApplications(appsData);
      setSummary(summaryData);
    } catch (err: any) {
      if (err?.response?.status === 401) {
        trackingService.logout();
      } else {
        setError(err?.response?.data?.detail || "Failed loading tracking data.");
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const filteredApps = applications.filter((app) => {
    if (statusFilter !== "ALL") {
      if (statusFilter === "NEEDS_ACTION") {
        if (!["ADDITIONAL_INFORMATION_REQUIRED", "DOCUMENTS_PENDING"].includes(app.status)) return false;
      } else if (statusFilter === "APPROVED") {
        if (!["APPROVED", "DISBURSED_OR_BENEFIT_RECEIVED"].includes(app.status)) return false;
      } else if (app.status !== statusFilter) {
        return false;
      }
    }
    if (typeFilter !== "ALL" && app.scheme_type.toLowerCase() !== typeFilter.toLowerCase()) {
      return false;
    }
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      const matchTitle = app.scheme_title.toLowerCase().includes(q);
      const matchDept = (app.department || "").toLowerCase().includes(q);
      const matchRef = (app.external_reference_number || "").toLowerCase().includes(q);
      if (!matchTitle && !matchDept && !matchRef) return false;
    }
    return true;
  });

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "APPROVED":
      case "DISBURSED_OR_BENEFIT_RECEIVED":
        return <Badge variant="success" className="font-semibold text-xs py-0.5">{status.replace(/_/g, " ")}</Badge>;
      case "SUBMITTED":
      case "UNDER_REVIEW":
        return <Badge variant="info" className="font-semibold text-xs py-0.5">{status.replace(/_/g, " ")}</Badge>;
      case "APPLICATION_IN_PROGRESS":
        return <Badge variant="warning" className="font-semibold text-xs py-0.5">IN PROGRESS</Badge>;
      case "ADDITIONAL_INFORMATION_REQUIRED":
      case "DOCUMENTS_PENDING":
        return <Badge variant="error" className="font-semibold text-xs py-0.5 flex items-center gap-1"><AlertCircle className="w-3 h-3" /> ACTION REQUIRED</Badge>;
      case "REJECTED":
        return <Badge variant="error" className="font-semibold text-xs py-0.5">REJECTED</Badge>;
      default:
        return <Badge variant="default" className="font-semibold text-xs py-0.5">{status.replace(/_/g, " ")}</Badge>;
    }
  };

  const getVerificationPill = (level: string) => {
    if (level.startsWith("OFFICIAL")) {
      return (
        <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-emerald-800 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded-full">
          <Shield className="w-3 h-3 text-emerald-600 fill-emerald-100" /> Official Verified
        </span>
      );
    }
    if (level === "USER_CONFIRMED") {
      return (
        <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-amber-800 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded-full">
          <HelpCircle className="w-3 h-3 text-amber-600" /> User Reported
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-slate-700 bg-slate-100 border border-slate-200 px-2 py-0.5 rounded-full">
        Pending Verification
      </span>
    );
  };

  if (!isAuthenticated) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center">
        <div className="w-16 h-16 bg-primary-50 text-primary-600 rounded-2xl flex items-center justify-center mx-auto mb-4 border border-primary-100 shadow-xs">
          <FileCheck2 className="w-8 h-8" />
        </div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">GovSchemes Application Tracker</h1>
        <p className="text-slate-600 text-sm max-w-md mx-auto mt-2 leading-relaxed">
          Centralized dashboard for tracking your welfare scheme and government loan applications across official portals with timeline audits and AI milestone assistance.
        </p>
        <div className="mt-8 flex justify-center gap-4">
          <Button
            variant="primary"
            onClick={() => setShowAuthModal(true)}
            className="px-6 py-2.5 font-semibold text-sm shadow-md"
          >
            Sign In / Register to View Applications
          </Button>
          <Button
            variant="outline"
            onClick={() => navigate("/schemes")}
            className="px-6 py-2.5 font-semibold text-sm"
          >
            Browse Schemes First
          </Button>
        </div>

        <CitizenAuthModal
          isOpen={showAuthModal}
          onClose={() => setShowAuthModal(false)}
          onSuccess={fetchDashboardData}
        />
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8 animate-in fade-in duration-200">
      {/* Top Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-6">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Application Tracking Dashboard</h1>
            <span className="px-2.5 py-0.5 text-xs font-semibold bg-emerald-100 text-emerald-800 rounded-full border border-emerald-200">
              Active Tracker
            </span>
          </div>
          <p className="text-slate-600 text-xs sm:text-sm mt-1">
            Manage your sovereign portal applications, verified timestamps, reference numbers, and AI assistance in one place.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button
            variant="outline"
            onClick={() => navigate("/schemes")}
            className="text-xs font-semibold flex items-center gap-1.5 h-9"
          >
            <PlusCircle className="w-4 h-4" /> Track New Scheme
          </Button>
        </div>
      </div>

      {error && (
        <div className="p-3 text-xs bg-rose-50 text-rose-700 rounded-lg border border-rose-200">
          {error}
        </div>
      )}

      {/* Summary Metrics Grid */}
      {summary && (
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-2xs">
            <div className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Total Tracked</div>
            <div className="text-2xl font-black text-slate-900 mt-1">{summary.total_tracked}</div>
            <div className="text-[11px] text-slate-500 mt-1">Applications</div>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-2xs">
            <div className="text-[11px] font-semibold text-amber-600 uppercase tracking-wider">In Progress</div>
            <div className="text-2xl font-black text-amber-700 mt-1">{summary.in_progress}</div>
            <div className="text-[11px] text-slate-500 mt-1">On Official Portals</div>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-2xs">
            <div className="text-[11px] font-semibold text-primary-600 uppercase tracking-wider">Submitted</div>
            <div className="text-2xl font-black text-primary-700 mt-1">{summary.submitted}</div>
            <div className="text-[11px] text-slate-500 mt-1">Awaiting review</div>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-2xs">
            <div className="text-[11px] font-semibold text-indigo-600 uppercase tracking-wider">Under Review</div>
            <div className="text-2xl font-black text-indigo-700 mt-1">{summary.under_review}</div>
            <div className="text-[11px] text-slate-500 mt-1">Department scrutiny</div>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-2xs">
            <div className="text-[11px] font-semibold text-emerald-600 uppercase tracking-wider">Approved / Disbursed</div>
            <div className="text-2xl font-black text-emerald-700 mt-1">{summary.approved + summary.disbursed_or_benefit_received}</div>
            <div className="text-[11px] text-slate-500 mt-1">Sanctioned & credited</div>
          </div>
          <div className={`p-4 rounded-xl border shadow-2xs ${summary.action_required > 0 ? "bg-rose-50 border-rose-200" : "bg-white border-slate-200"}`}>
            <div className="text-[11px] font-semibold text-rose-600 uppercase tracking-wider">Action Needed</div>
            <div className="text-2xl font-black text-rose-700 mt-1">{summary.action_required}</div>
            <div className="text-[11px] text-rose-600/80 mt-1">Pending queries/docs</div>
          </div>
        </div>
      )}

      {/* Filter and Search Bar */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-2xs space-y-4">
        <div className="flex flex-col sm:flex-row gap-3 items-center justify-between">
          <div className="relative w-full sm:w-80">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
            <input
              type="text"
              placeholder="Search by scheme, ref #, or dept..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-9 pr-3 py-2 text-xs sm:text-sm border border-slate-200 rounded-lg focus:outline-hidden focus:ring-2 focus:ring-primary-500"
            />
          </div>

          <div className="flex items-center gap-2 w-full sm:w-auto overflow-x-auto pb-1 sm:pb-0">
            <div className="flex bg-slate-100 p-0.5 rounded-lg border border-slate-200 text-xs">
              <button
                onClick={() => setTypeFilter("ALL")}
                className={`px-3 py-1.5 rounded-md font-semibold transition-all ${typeFilter === "ALL" ? "bg-white text-slate-900 shadow-2xs" : "text-slate-600 hover:text-slate-900"}`}
              >
                All
              </button>
              <button
                onClick={() => setTypeFilter("scheme")}
                className={`px-3 py-1.5 rounded-md font-semibold transition-all ${typeFilter === "scheme" ? "bg-white text-slate-900 shadow-2xs" : "text-slate-600 hover:text-slate-900"}`}
              >
                Schemes
              </button>
              <button
                onClick={() => setTypeFilter("loan")}
                className={`px-3 py-1.5 rounded-md font-semibold transition-all ${typeFilter === "loan" ? "bg-white text-slate-900 shadow-2xs" : "text-slate-600 hover:text-slate-900"}`}
              >
                Loans
              </button>
            </div>
          </div>
        </div>

        {/* Status Filter Chips */}
        <div className="flex items-center gap-1.5 overflow-x-auto pb-1 pt-1 text-xs border-t border-slate-100">
          <span className="text-slate-400 font-semibold mr-1 flex items-center gap-1 shrink-0">
            <Filter className="w-3 h-3" /> Status:
          </span>
          {[
            { id: "ALL", label: "All Statuses" },
            { id: "APPLICATION_IN_PROGRESS", label: "In Progress" },
            { id: "SUBMITTED", label: "Submitted" },
            { id: "UNDER_REVIEW", label: "Under Review" },
            { id: "NEEDS_ACTION", label: "Action Required" },
            { id: "APPROVED", label: "Approved / Disbursed" },
          ].map((item) => (
            <button
              key={item.id}
              onClick={() => setStatusFilter(item.id)}
              className={`px-2.5 py-1 rounded-full font-medium whitespace-nowrap transition-all ${
                statusFilter === item.id
                  ? "bg-slate-900 text-white shadow-xs"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200 hover:text-slate-900"
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>

      {/* Applications Cards List */}
      {loading ? (
        <div className="p-12 text-center text-slate-500 bg-white rounded-xl border border-slate-200">
          Loading your verified applications...
        </div>
      ) : filteredApps.length === 0 ? (
        <div className="p-12 text-center bg-white rounded-xl border border-slate-200 space-y-3">
          <div className="w-12 h-12 bg-slate-100 text-slate-400 rounded-full flex items-center justify-center mx-auto">
            <Layers className="w-6 h-6" />
          </div>
          <h3 className="font-bold text-slate-900 text-base">No tracked applications found</h3>
          <p className="text-xs text-slate-500 max-w-sm mx-auto">
            {searchQuery || statusFilter !== "ALL"
              ? "Try adjusting your search criteria or status filter to see other applications."
              : "You have not started tracking any government schemes or loans yet."}
          </p>
          <div className="pt-2">
            <Button variant="primary" onClick={() => navigate("/schemes")} className="text-xs px-5 py-2">
              Browse Government Schemes
            </Button>
          </div>
        </div>
      ) : (
        <div className="space-y-3">
          {filteredApps.map((app) => (
            <div
              key={app.id}
              className="bg-white rounded-xl border border-slate-200 p-5 hover:border-primary-300 hover:shadow-xs transition-all space-y-4"
            >
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="space-y-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-xs font-mono font-semibold text-slate-500">#{app.id}</span>
                    <span className="text-[11px] font-bold uppercase tracking-wider text-primary-700 bg-primary-50 px-2 py-0.5 rounded-sm">
                      {app.scheme_type}
                    </span>
                    <h3 className="text-base font-bold text-slate-900 hover:text-primary-600 cursor-pointer" onClick={() => navigate(`/applications/${app.id}`)}>
                      {app.scheme_title}
                    </h3>
                  </div>
                  <div className="flex items-center gap-3 text-xs text-slate-600 flex-wrap">
                    <span className="flex items-center gap-1">
                      <Building2 className="w-3.5 h-3.5 text-slate-400" /> {app.department || "Government of India"}
                    </span>
                    <span>•</span>
                    <span>Category: <strong className="text-slate-800">{app.category || "General"}</strong></span>
                  </div>
                </div>

                <div className="flex items-center gap-2 self-start sm:self-center shrink-0">
                  {getStatusBadge(app.status)}
                  {getVerificationPill(app.verification_level)}
                </div>
              </div>

              {/* Progress & Reference Bar */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3 pt-3 border-t border-slate-100 text-xs text-slate-600">
                <div>
                  <span className="text-slate-400 font-semibold block">Application Reference #:</span>
                  <span className="font-mono font-medium text-slate-800">
                    {app.external_reference_number ? (
                      <span className="bg-slate-100 px-2 py-0.5 rounded-sm">{app.external_reference_number}</span>
                    ) : (
                      <span className="text-slate-400 italic">Not yet recorded</span>
                    )}
                  </span>
                </div>

                <div>
                  <span className="text-slate-400 font-semibold block">Next Scheduled Action:</span>
                  <span className="font-medium text-slate-800 truncate block">
                    {app.next_action || "Monitor official sovereign portal"}
                  </span>
                </div>

                <div>
                  <span className="text-slate-400 font-semibold block">Timeline Milestone:</span>
                  <span className="font-medium text-slate-800">
                    {app.timeline_events.length} audit event{app.timeline_events.length === 1 ? "" : "s"} logged
                  </span>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center justify-between pt-2">
                <div className="text-[11px] text-slate-400 flex items-center gap-1">
                  <Calendar className="w-3 h-3" /> Tracked since: {app.initiated_at ? new Date(app.initiated_at).toLocaleDateString() : "N/A"}
                </div>
                <div className="flex items-center gap-2">
                  {app.official_application_url && (
                    <Button
                      variant="outline"
                      className="text-xs px-3 py-1.5 h-8 flex items-center gap-1 text-slate-700"
                      onClick={() => window.open(app.official_application_url!, "_blank", "noopener,noreferrer")}
                    >
                      Official Portal <ExternalLink className="w-3 h-3" />
                    </Button>
                  )}
                  <Button
                    variant="primary"
                    onClick={() => navigate(`/applications/${app.id}`)}
                    className="text-xs px-4 py-1.5 h-8 flex items-center gap-1 font-semibold"
                  >
                    View Timeline & Assistant <ArrowRight className="w-3 h-3" />
                  </Button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
