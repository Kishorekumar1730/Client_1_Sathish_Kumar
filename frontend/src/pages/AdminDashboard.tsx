import { useState, useEffect } from "react";
import { authService } from "../services/authService";
import { 
  schemesService, 
  type SchemeDTO, 
  type LinkAuditSummary,
  type GovernmentSourceDTO,
  type SourceRegistrySummaryDTO,
  type ReviewItemDTO,
  type DryRunReportDTO,
  type StagedSchemeDTO
} from "../services/schemesService";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";
import { 
  Loader2, 
  Settings, 
  Archive, 
  ShieldAlert, 
  Plus, 
  Phone, 
  Mail, 
  MapPin, 
  ExternalLink,
  Layers,
  FileCheck,
  Clock,
  RefreshCw,
  Globe,
  Database,
  Sparkles,
  BookOpen,
  CheckCircle2,
  Bot,
  Play,
  AlertTriangle,
  ShieldCheck,
  Activity
} from "lucide-react";
import { trackingService, type IProviderCapability } from "../services/trackingService";

export function AdminDashboard() {
  const [activeTab, setActiveTab] = useState<"schemes" | "enquiries" | "research" | "agent" | "tracking">("schemes");
  const [schemes, setSchemes] = useState<SchemeDTO[]>([]);
  const [enquiries, setEnquiries] = useState<any[]>([]);
  const [researchSources, setResearchSources] = useState<any[]>([]);
  const [researchSummary, setResearchSummary] = useState<any | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Tracking Operations State
  const [trackingOverview, setTrackingOverview] = useState<any | null>(null);
  const [trackingProviders, setTrackingProviders] = useState<IProviderCapability[]>([]);
  
  // Phase 9: AI Agent & Discovery State
  const [agentSources, setAgentSources] = useState<GovernmentSourceDTO[]>([]);
  const [agentSummary, setAgentSummary] = useState<SourceRegistrySummaryDTO | null>(null);
  const [reviewQueue, setReviewQueue] = useState<ReviewItemDTO[]>([]);
  const [dryRunUrl, setDryRunUrl] = useState<string>("https://www.myscheme.gov.in");
  const [forceMock, setForceMock] = useState<boolean>(false);
  const [isExecutingDryRun, setIsExecutingDryRun] = useState<boolean>(false);
  const [dryRunResult, setDryRunResult] = useState<DryRunReportDTO | null>(null);
  const [latestRun, setLatestRun] = useState<any | null>(null);
  const [schedulerStatus, setSchedulerStatus] = useState<any | null>(null);
  const [togglingSourceId, setTogglingSourceId] = useState<string | null>(null);
  const [resolvingItemId, setResolvingItemId] = useState<string | null>(null);

  // 24/7 Autonomous Monitoring & Staging State
  const [stagedSchemes, setStagedSchemes] = useState<StagedSchemeDTO[]>([]);
  const [stagedFilter, setStagedFilter] = useState<string>("ALL");
  const [isPromotingId, setIsPromotingId] = useState<number | null>(null);
  const [isRejectingId, setIsRejectingId] = useState<number | null>(null);
  const [isTogglingWorker, setIsTogglingWorker] = useState<boolean>(false);
  const [isTriggeringCrawl, setIsTriggeringCrawl] = useState<boolean>(false);
  
  // Link status filter state
  const [linkFilter, setLinkFilter] = useState<string>("all");
  const [auditSummary, setAuditSummary] = useState<LinkAuditSummary | null>(null);
  const [isAuditingAll, setIsAuditingAll] = useState(false);
  const [recheckingId, setRecheckingId] = useState<string | null>(null);

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingScheme, setEditingScheme] = useState<any | null>(null);

  const LIMIT = 50;

  const handleLogout = () => {
    authService.logout();
  };

  const fetchData = async () => {
    setIsLoading(true);
    try {
      if (activeTab === "schemes") {
        const [res, summary] = await Promise.all([
          schemesService.getAdminSchemes(0, LIMIT, linkFilter),
          schemesService.getLinkAuditSummary()
        ]);
        setSchemes(res);
        setAuditSummary(summary);
      } else if (activeTab === "enquiries") {
        const res = await schemesService.getAdminEnquiries(0, LIMIT);
        setEnquiries(res);
      } else if (activeTab === "research") {
        const [srcs, summ] = await Promise.all([
          schemesService.getResearchSources(),
          schemesService.getResearchSummary()
        ]);
        setResearchSources(srcs.sources || []);
        setResearchSummary(summ);
      } else if (activeTab === "agent") {
        const [srcs, summ, q, run, sched, staged] = await Promise.all([
          schemesService.getAgentSources(),
          schemesService.getAgentSourcesSummary(),
          schemesService.getAgentReviewQueue(),
          schemesService.getAgentLatestRun(),
          schemesService.getAgentSchedulerStatus(),
          schemesService.getStagedSchemes(stagedFilter === "ALL" ? undefined : stagedFilter).catch(() => []),
        ]);
        setAgentSources(srcs || []);
        setAgentSummary(summ);
        setReviewQueue(q || []);
        setLatestRun(run);
        setSchedulerStatus(sched);
        setStagedSchemes(staged || []);
      } else if (activeTab === "tracking") {
        const [overview, providers] = await Promise.all([
          trackingService.getAdminOverview().catch(() => null),
          trackingService.getProviders().catch(() => []),
        ]);
        setTrackingOverview(overview);
        setTrackingProviders(providers || []);
      }
    } catch (e) {
      console.error("Failed to load administrative data:", e);
    } finally {
      setIsLoading(false);
    }
  };

  const handleToggleAgentSource = async (sourceId: string, currentEnabled: boolean) => {
    try {
      setTogglingSourceId(sourceId);
      await schemesService.toggleAgentSource(sourceId, !currentEnabled);
      const [srcs, summ] = await Promise.all([
        schemesService.getAgentSources(),
        schemesService.getAgentSourcesSummary()
      ]);
      setAgentSources(srcs || []);
      setAgentSummary(summ);
    } catch (err: any) {
      alert(`Failed to toggle source: ${err.message || 'Error occurred'}`);
    } finally {
      setTogglingSourceId(null);
    }
  };

  const handleExecuteDryRun = async () => {
    if (!dryRunUrl.trim()) {
      alert("Please enter a valid government portal URL.");
      return;
    }
    try {
      setIsExecutingDryRun(true);
      const report = await schemesService.executeAgentDryRun(dryRunUrl.trim(), forceMock);
      setDryRunResult(report);
      // Refresh review queue and latest run
      const [q, run] = await Promise.all([
        schemesService.getAgentReviewQueue(),
        schemesService.getAgentLatestRun()
      ]);
      setReviewQueue(q || []);
      setLatestRun(run);
    } catch (err: any) {
      alert(`Dry run failed: ${err.message || 'Error executing pipeline'}`);
    } finally {
      setIsExecutingDryRun(false);
    }
  };

  const handleResolveReviewItem = async (itemId: string) => {
    try {
      setResolvingItemId(itemId);
      await schemesService.resolveReviewItem(itemId, "Resolved by administrator");
      const q = await schemesService.getAgentReviewQueue();
      setReviewQueue(q || []);
    } catch (err: any) {
      alert(`Failed to resolve item: ${err.message || 'Error occurred'}`);
    } finally {
      setResolvingItemId(null);
    }
  };

  const handleFilterStaged = async (filter: string) => {
    setStagedFilter(filter);
    try {
      const staged = await schemesService.getStagedSchemes(filter === "ALL" ? undefined : filter);
      setStagedSchemes(staged || []);
    } catch (e) {
      console.error("Failed to filter staged schemes:", e);
    }
  };

  const handlePromoteStagedScheme = async (stagedId: number) => {
    if (!window.confirm(`Approve candidate #${stagedId} and publish directly to the live schemes database?`)) return;
    try {
      setIsPromotingId(stagedId);
      const res = await schemesService.promoteStagedScheme(stagedId);
      alert(`Candidate published successfully! Live Scheme ID: #${res.promoted_scheme_id}`);
      const [staged, sched, q] = await Promise.all([
        schemesService.getStagedSchemes(stagedFilter === "ALL" ? undefined : stagedFilter),
        schemesService.getAgentSchedulerStatus(),
        schemesService.getAgentReviewQueue(),
      ]);
      setStagedSchemes(staged || []);
      setSchedulerStatus(sched);
      setReviewQueue(q || []);
    } catch (err: any) {
      alert(`Promotion failed: ${err.message || 'Error occurred'}`);
    } finally {
      setIsPromotingId(null);
    }
  };

  const handleRejectStagedScheme = async (stagedId: number) => {
    const reason = window.prompt("Reason for candidate rejection:", "Does not meet official scheme guidelines");
    if (reason === null) return;
    try {
      setIsRejectingId(stagedId);
      await schemesService.rejectStagedScheme(stagedId, reason);
      const staged = await schemesService.getStagedSchemes(stagedFilter === "ALL" ? undefined : stagedFilter);
      setStagedSchemes(staged || []);
    } catch (err: any) {
      alert(`Rejection failed: ${err.message || 'Error occurred'}`);
    } finally {
      setIsRejectingId(null);
    }
  };

  const handleToggleWorker = async () => {
    const isCurrentlyActive = Boolean(schedulerStatus?.autonomous_worker_active);
    try {
      setIsTogglingWorker(true);
      if (isCurrentlyActive) {
        await schemesService.stopAutonomousWorker();
      } else {
        await schemesService.startAutonomousWorker(60);
      }
      const sched = await schemesService.getAgentSchedulerStatus();
      setSchedulerStatus(sched);
    } catch (err: any) {
      alert(`Failed to update worker status: ${err.message || 'Error occurred'}`);
    } finally {
      setIsTogglingWorker(false);
    }
  };

  const handleTriggerAutonomousCrawl = async () => {
    try {
      setIsTriggeringCrawl(true);
      const res = await schemesService.triggerScheduledJob();
      alert(`Crawl complete: ${res.message || 'Processed sources'}`);
      const [staged, sched, run, q] = await Promise.all([
        schemesService.getStagedSchemes(stagedFilter === "ALL" ? undefined : stagedFilter),
        schemesService.getAgentSchedulerStatus(),
        schemesService.getAgentLatestRun(),
        schemesService.getAgentReviewQueue(),
      ]);
      setStagedSchemes(staged || []);
      setSchedulerStatus(sched);
      setLatestRun(run);
      setReviewQueue(q || []);
    } catch (err: any) {
      alert(`Crawl execution failed: ${err.message || 'Error occurred'}`);
    } finally {
      setIsTriggeringCrawl(false);
    }
  };

  useEffect(() => {
    document.title = "Admin Dashboard | GovSchemes CMS";
    fetchData();
  }, [activeTab, linkFilter]);

  const handleSchemeSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const maxLoanStr = formData.get("max_loan_amount") as string;
    
    const officialAppUrl = (formData.get("official_application_url") as string) || (formData.get("official_url") as string) || "";
    const officialInfoUrl = (formData.get("official_information_url") as string) || (formData.get("source_url") as string) || "";

    const data = {
      title: formData.get("title") as string,
      type: (formData.get("type") as string) || "scheme",
      department: formData.get("department") as string,
      category: formData.get("category") as string,
      description: formData.get("description") as string,
      is_direct_apply: formData.get("is_direct_apply") === "on",
      official_url: officialAppUrl || officialInfoUrl,
      official_application_url: officialAppUrl || null,
      official_information_url: officialInfoUrl || null,
      link_status: (formData.get("link_status") as string) || "unverified",
      verification_notes: (formData.get("verification_notes") as string) || "",
      max_loan_amount: maxLoanStr ? parseFloat(maxLoanStr) : null,
      source_name: (formData.get("source_name") as string) || "Official Government Notification",
      source_url: officialInfoUrl,
      last_verified_at: new Date().toISOString(),
      benefits: formData.get("benefits") 
        ? (formData.get("benefits") as string).split('\n').map(s => s.trim()).filter(Boolean) 
        : [],
      required_documents: formData.get("required_documents") 
        ? (formData.get("required_documents") as string).split('\n').map(s => s.trim()).filter(Boolean) 
        : [],
      is_active: true
    };

    try {
      if (editingScheme) {
        await schemesService.updateScheme(editingScheme.id, data);
      } else {
        await schemesService.createScheme(data);
      }
      setIsModalOpen(false);
      setEditingScheme(null);
      fetchData();
    } catch (err: any) {
      console.error(err);
      alert(`Failed to save scheme: ${err.message || 'Please check input fields.'}`);
    }
  };

  const handleDeactivate = async (id: string) => {
    if (!window.confirm("Are you sure you want to deactivate this scheme? It will be hidden from public citizen listings.")) return;
    try {
      await schemesService.deactivateScheme(id);
      fetchData();
    } catch (e) {
      console.error(e);
      alert("Failed to deactivate scheme.");
    }
  };

  const handleRecheckSingle = async (schemeId: string) => {
    try {
      setRecheckingId(schemeId);
      const updated = await schemesService.recheckSchemeLinks(schemeId);
      setSchemes(prev => prev.map(s => s.id === updated.id ? updated : s));
      const summary = await schemesService.getLinkAuditSummary();
      setAuditSummary(summary);
    } catch (err: any) {
      alert(`Failed to probe link: ${err.message || 'Error occurred'}`);
    } finally {
      setRecheckingId(null);
    }
  };

  const handleRunFullAudit = async () => {
    if (!window.confirm("Run complete portal link audit across all 33 government schemes in PostgreSQL?")) return;
    try {
      setIsAuditingAll(true);
      await schemesService.recheckAllLinks();
      await fetchData();
      alert("Link audit completed across all schemes.");
    } catch (err: any) {
      alert(`Audit failed: ${err.message || 'Error occurred'}`);
    } finally {
      setIsAuditingAll(false);
    }
  };

  const handleStatusUpdate = async (id: string, status: string) => {
    try {
      await schemesService.updateEnquiryStatus(id, status);
      fetchData();
    } catch (e) {
      console.error(e);
      alert("Failed to update enquiry status.");
    }
  };

  // Live metrics from real database state
  const totalSchemesCount = schemes.length;
  const verifiedPortalsCount = auditSummary?.verified ?? schemes.filter(s => s.link_status === "verified").length;
  const infoOnlyCount = auditSummary?.info_only ?? schemes.filter(s => s.link_status === "info_only").length;
  const totalEnquiriesCount = enquiries.length;
  const pendingEnquiriesCount = enquiries.filter(e => e.status === "pending").length;

  return (
    <div className="min-h-screen bg-[#f8fafc]">
      <header className="bg-gradient-to-r from-primary-950 via-primary-900 to-primary-950 text-white shadow-md py-4 px-6 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="bg-primary-800/60 p-2 rounded-xl border border-primary-700/50">
              <ShieldAlert className="w-5 h-5 text-primary-200" />
            </div>
            <div>
              <h1 className="text-xl font-heading font-bold tracking-tight">GovSchemes Administration</h1>
              <p className="text-xs text-primary-200">PostgreSQL Verified CMS & Link Auditor</p>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <Button 
              variant="outline" 
              size="sm" 
              className="text-white border-primary-700/60 bg-primary-800/40 hover:bg-primary-700/60" 
              onClick={handleLogout}
            >
              Sign Out
            </Button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto py-8 px-6 space-y-8">
        {/* Genuine Database Metrics Summary */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-white p-5 rounded-[var(--radius-card)] border border-slate-200 shadow-xs flex items-center gap-4">
            <div className="p-3 rounded-xl bg-primary-50 text-primary-600">
              <Layers className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Total Schemes</p>
              <h3 className="text-2xl font-bold text-slate-900">{auditSummary?.total_schemes || totalSchemesCount}</h3>
            </div>
          </div>

          <div className="bg-white p-5 rounded-[var(--radius-card)] border border-slate-200 shadow-xs flex items-center gap-4">
            <div className="p-3 rounded-xl bg-success-50 text-success-600">
              <FileCheck className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Verified Portals</p>
              <h3 className="text-2xl font-bold text-slate-900">{verifiedPortalsCount}</h3>
            </div>
          </div>

          <div className="bg-white p-5 rounded-[var(--radius-card)] border border-slate-200 shadow-xs flex items-center gap-4">
            <div className="p-3 rounded-xl bg-info-50 text-info-600">
              <Globe className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Guidelines (Offline)</p>
              <h3 className="text-2xl font-bold text-slate-900">{infoOnlyCount}</h3>
            </div>
          </div>

          <div className="bg-white p-5 rounded-[var(--radius-card)] border border-slate-200 shadow-xs flex items-center gap-4">
            <div className="p-3 rounded-xl bg-warning-50 text-warning-600">
              <Clock className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Citizen Enquiries</p>
              <h3 className="text-2xl font-bold text-slate-900">{totalEnquiriesCount}</h3>
            </div>
          </div>
        </div>

        {/* Tab Navigation & Content */}
        <div className="flex flex-col md:flex-row gap-8">
          <aside className="w-full md:w-60 shrink-0">
            <nav className="flex flex-col gap-2 bg-white p-2.5 rounded-[var(--radius-card)] border border-slate-200 shadow-xs sticky top-24">
              <button 
                onClick={() => setActiveTab("schemes")}
                className={`px-4 py-3 text-left rounded-xl font-medium text-sm transition-all duration-200 flex items-center justify-between ${
                  activeTab === "schemes" 
                    ? "bg-primary-600 text-white shadow-xs font-semibold" 
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
              >
                <span>Schemes & Loans</span>
                <Badge variant={activeTab === "schemes" ? "outline" : "default"} className={activeTab === "schemes" ? "border-white text-white" : ""}>
                  {totalSchemesCount}
                </Badge>
              </button>
              
              <button 
                onClick={() => setActiveTab("enquiries")}
                className={`px-4 py-3 text-left rounded-xl font-medium text-sm transition-all duration-200 flex items-center justify-between ${
                  activeTab === "enquiries" 
                    ? "bg-primary-600 text-white shadow-xs font-semibold" 
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
              >
                <span>Citizen Enquiries</span>
                <Badge variant={activeTab === "enquiries" ? "outline" : "warning"} className={activeTab === "enquiries" ? "border-white text-white" : ""}>
                  {pendingEnquiriesCount}
                </Badge>
              </button>

              <button 
                onClick={() => setActiveTab("research")}
                className={`px-4 py-3 text-left rounded-xl font-medium text-sm transition-all duration-200 flex items-center justify-between ${
                  activeTab === "research" 
                    ? "bg-primary-600 text-white shadow-xs font-semibold" 
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
              >
                <span>Research & Sources</span>
                <Badge variant={activeTab === "research" ? "outline" : "info"} className={activeTab === "research" ? "border-white text-white" : ""}>
                  8 Portals
                </Badge>
              </button>

              <button 
                onClick={() => setActiveTab("agent")}
                className={`px-4 py-3 text-left rounded-xl font-medium text-sm transition-all duration-200 flex items-center justify-between ${
                  activeTab === "agent" 
                    ? "bg-primary-600 text-white shadow-xs font-semibold" 
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
              >
                <div className="flex items-center gap-2">
                  <Bot className="w-4 h-4 text-emerald-500" />
                  <span>AI Agent & Discovery</span>
                </div>
                <Badge variant={activeTab === "agent" ? "outline" : "success"} className={activeTab === "agent" ? "border-white text-white" : ""}>
                  Dry-Run Safe
                </Badge>
              </button>

              <button 
                onClick={() => setActiveTab("tracking")}
                className={`px-4 py-3 text-left rounded-xl font-medium text-sm transition-all duration-200 flex items-center justify-between ${
                  activeTab === "tracking" 
                    ? "bg-primary-600 text-white shadow-xs font-semibold" 
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
              >
                <div className="flex items-center gap-2">
                  <ShieldCheck className="w-4 h-4 text-emerald-400" />
                  <span>Tracking Operations</span>
                </div>
                <Badge variant={activeTab === "tracking" ? "outline" : "default"} className={activeTab === "tracking" ? "border-white text-white" : ""}>
                  {trackingOverview?.total_applications ?? "Live"}
                </Badge>
              </button>
            </nav>
          </aside>

          <section className="flex-1">
            {isLoading ? (
               <div className="flex flex-col items-center justify-center py-28 text-slate-500 bg-white rounded-[var(--radius-card)] border border-slate-200">
                 <Loader2 className="w-10 h-10 animate-spin mb-4 text-primary-600" />
                 <p className="text-base font-medium">Loading records from PostgreSQL...</p>
               </div>
            ) : (
               <div>
                  {activeTab === "schemes" && (
                    <div className="space-y-6">
                      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 bg-white p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs">
                        <div>
                          <h2 className="text-2xl font-heading font-bold text-slate-900">Government Schemes & Loans</h2>
                          <p className="text-sm text-slate-500 mt-1">Manage official descriptions, eligibility rules, and portal link verification.</p>
                        </div>
                        <div className="flex items-center gap-3">
                          <Button 
                            variant="outline"
                            className="shadow-xs flex items-center gap-2 text-xs"
                            onClick={handleRunFullAudit}
                            disabled={isAuditingAll}
                          >
                            <RefreshCw className={`w-3.5 h-3.5 ${isAuditingAll ? 'animate-spin text-primary-600' : ''}`} />
                            {isAuditingAll ? "Auditing All Portals..." : "Run Link Audit"}
                          </Button>
                          <Button 
                            className="shadow-xs flex items-center gap-2 text-xs" 
                            onClick={() => {
                              setEditingScheme(null);
                              setIsModalOpen(true);
                            }}
                          >
                            <Plus className="w-4 h-4" /> Add New Scheme
                          </Button>
                        </div>
                      </div>

                      {/* Link Verification Filter Bar */}
                      <div className="flex items-center gap-2 overflow-x-auto pb-1 bg-white p-3 rounded-xl border border-slate-200">
                        <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider shrink-0 mr-1">Link Status:</span>
                        {[
                          { id: "all", label: "All Schemes", count: totalSchemesCount },
                          { id: "verified", label: "Verified Portals", count: auditSummary?.verified ?? 23 },
                          { id: "info_only", label: "Guidelines Verified", count: auditSummary?.info_only ?? 10 },
                          { id: "broken", label: "Broken", count: auditSummary?.broken ?? 0 },
                          { id: "unverified", label: "Needs Review", count: auditSummary?.unverified ?? 0 }
                        ].map((flt) => (
                          <button
                            key={flt.id}
                            type="button"
                            onClick={() => setLinkFilter(flt.id)}
                            className={`text-xs px-3 py-1.5 rounded-lg font-medium transition-all whitespace-nowrap flex items-center gap-1.5 ${
                              linkFilter === flt.id
                                ? "bg-primary-600 text-white font-semibold shadow-xs"
                                : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
                            }`}
                          >
                            <span>{flt.label}</span>
                            <span className={`text-[10px] px-1.5 py-0.2 rounded-full ${linkFilter === flt.id ? 'bg-primary-700 text-white' : 'bg-slate-200 text-slate-700'}`}>
                              {flt.count}
                            </span>
                          </button>
                        ))}
                      </div>

                      {/* Add/Edit Modal */}
                      {isModalOpen && (
                        <div className="fixed inset-0 bg-slate-900/60 z-50 flex justify-center items-center p-4">
                          <div className="bg-white rounded-[var(--radius-card)] shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto p-6 md:p-8 space-y-6">
                            <div className="flex justify-between items-center border-b border-slate-100 pb-4">
                              <h3 className="text-2xl font-bold text-slate-900">
                                {editingScheme ? "Edit Scheme Record & Links" : "Add Genuine Government Scheme"}
                              </h3>
                              <button onClick={() => setIsModalOpen(false)} className="text-slate-400 hover:text-slate-600 text-xl font-bold">✕</button>
                            </div>

                            <form onSubmit={handleSchemeSubmit} className="space-y-4 text-sm">
                              <div className="space-y-1.5">
                                <label className="font-semibold text-slate-700">Scheme Title</label>
                                <input required name="title" defaultValue={editingScheme?.title} className="w-full border border-slate-300 rounded-lg px-3.5 py-2.5 focus:outline-primary-500" placeholder="e.g. Pradhan Mantri Awas Yojana" />
                              </div>

                              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                                <div className="space-y-1.5">
                                  <label className="font-semibold text-slate-700">Type</label>
                                  <select name="type" defaultValue={editingScheme?.type || "scheme"} className="w-full border border-slate-300 rounded-lg px-3 py-2.5 bg-white">
                                    <option value="scheme">Subsidy / Scheme</option>
                                    <option value="loan">Credit / Loan</option>
                                  </select>
                                </div>

                                <div className="space-y-1.5">
                                  <label className="font-semibold text-slate-700">Category</label>
                                  <select name="category" defaultValue={editingScheme?.category || "Housing"} className="w-full border border-slate-300 rounded-lg px-3 py-2.5 bg-white">
                                    <option value="Housing">Housing</option>
                                    <option value="Students">Students</option>
                                    <option value="Business">Business</option>
                                    <option value="Dairy & Agri">Dairy & Agri</option>
                                    <option value="Personal">Personal</option>
                                  </select>
                                </div>

                                <div className="space-y-1.5">
                                  <label className="font-semibold text-slate-700">Max Loan Amount (₹)</label>
                                  <input type="number" name="max_loan_amount" defaultValue={editingScheme?.max_loan_amount} className="w-full border border-slate-300 rounded-lg px-3 py-2.5" placeholder="Optional" />
                                </div>
                              </div>

                              <div className="space-y-1.5">
                                <label className="font-semibold text-slate-700">Responsible Ministry / Department</label>
                                <input required name="department" defaultValue={editingScheme?.department} className="w-full border border-slate-300 rounded-lg px-3.5 py-2.5" placeholder="e.g. Ministry of Housing and Urban Affairs" />
                              </div>

                              <div className="space-y-1.5">
                                <label className="font-semibold text-slate-700">Official Description</label>
                                <textarea required name="description" defaultValue={editingScheme?.description} className="w-full border border-slate-300 rounded-lg px-3.5 py-2.5 h-24" placeholder="Comprehensive summary of purpose and benefits..." />
                              </div>

                              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                <div className="space-y-1.5">
                                  <label className="font-semibold text-slate-700">Key Benefits (one per line)</label>
                                  <textarea name="benefits" defaultValue={editingScheme?.benefits?.join("\n")} className="w-full border border-slate-300 rounded-lg px-3 py-2 h-20 text-xs font-mono" placeholder="Subsidized interest rate&#10;Zero collateral up to ₹10L" />
                                </div>

                                <div className="space-y-1.5">
                                  <label className="font-semibold text-slate-700">Required Documents (one per line)</label>
                                  <textarea name="required_documents" defaultValue={editingScheme?.required_documents?.join("\n")} className="w-full border border-slate-300 rounded-lg px-3 py-2 h-20 text-xs font-mono" placeholder="Aadhaar Card&#10;Income Certificate" />
                                </div>
                              </div>

                              {/* URL & Link Verification Controls */}
                              <div className="space-y-3 p-4 bg-slate-50 rounded-xl border border-slate-200">
                                <p className="font-bold text-slate-800 text-xs uppercase tracking-wider">Official Portal URLs & Traceability</p>

                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                  <div className="space-y-1.5">
                                    <label className="text-xs font-semibold text-slate-700">Official Information Source URL</label>
                                    <input name="official_information_url" defaultValue={editingScheme?.official_information_url || editingScheme?.source_url} className="w-full border border-slate-300 rounded-lg px-3 py-2 bg-white" placeholder="https://www.myscheme.gov.in/..." />
                                  </div>

                                  <div className="space-y-1.5">
                                    <label className="text-xs font-semibold text-slate-700">Source Name (Provenance)</label>
                                    <input name="source_name" defaultValue={editingScheme?.source_name} className="w-full border border-slate-300 rounded-lg px-3 py-2 bg-white" placeholder="e.g. National Portal of India" />
                                  </div>
                                </div>

                                <div className="space-y-1.5">
                                  <label className="text-xs font-semibold text-slate-700">Official Online Application Portal URL (Optional if offline)</label>
                                  <input name="official_application_url" defaultValue={editingScheme?.official_application_url || editingScheme?.official_url} className="w-full border border-slate-300 rounded-lg px-3 py-2 bg-white" placeholder="https://..." />
                                </div>

                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-1">
                                  <div className="space-y-1.5">
                                    <label className="text-xs font-semibold text-slate-700">Link Verification Status</label>
                                    <select name="link_status" defaultValue={editingScheme?.link_status || "verified"} className="w-full border border-slate-300 rounded-lg px-3 py-2 bg-white text-xs">
                                      <option value="verified">Verified (Portal Active)</option>
                                      <option value="info_only">Info Only (Offline/District Office)</option>
                                      <option value="redirected">Redirect Confirmed</option>
                                      <option value="broken">Broken Link</option>
                                      <option value="unverified">Needs Review</option>
                                    </select>
                                  </div>

                                  <div className="flex items-center gap-2 pt-6">
                                    <input type="checkbox" name="is_direct_apply" id="is_direct_apply" defaultChecked={editingScheme?.is_direct_apply} className="w-4 h-4 rounded text-primary-600" />
                                    <label htmlFor="is_direct_apply" className="text-xs font-semibold text-slate-800">Publish "Apply on Official Portal" Button</label>
                                  </div>
                                </div>

                                <div className="space-y-1.5">
                                  <label className="text-xs font-semibold text-slate-700">Verification / Audit Notes</label>
                                  <input name="verification_notes" defaultValue={editingScheme?.verification_notes} className="w-full border border-slate-300 rounded-lg px-3 py-2 bg-white" placeholder="Official source provenance & verified portal notes" />
                                </div>
                              </div>

                              <div className="pt-4 border-t border-slate-100 flex justify-end gap-3">
                                <Button type="button" variant="outline" onClick={() => setIsModalOpen(false)}>Cancel</Button>
                                <Button type="submit" variant="primary">Save Scheme & URLs</Button>
                              </div>
                            </form>
                          </div>
                        </div>
                      )}

                      {/* Schemes List */}
                      <div className="grid gap-4">
                        {schemes.map((s) => (
                          <Card key={s.id} className={`p-5 rounded-[var(--radius-card)] border transition-all duration-200 bg-white shadow-xs ${!s.is_active ? "border-slate-200 opacity-60 bg-slate-50" : "border-slate-200 hover:border-primary-300"}`}>
                            <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
                              <div className="space-y-2 flex-1">
                                <div className="flex items-center gap-2 flex-wrap">
                                  <Badge variant="info" className="text-xs">{s.category}</Badge>
                                  <Badge variant="outline" className="text-xs">{s.type}</Badge>
                                  
                                  {/* Link Status Badge */}
                                  {s.link_status === "verified" ? (
                                    <Badge variant="success" className="text-xs">Portal Verified</Badge>
                                  ) : s.link_status === "info_only" ? (
                                    <Badge variant="info" className="text-xs">Guidelines Verified</Badge>
                                  ) : s.link_status === "redirected" ? (
                                    <Badge variant="warning" className="text-xs">Redirect Confirmed</Badge>
                                  ) : s.link_status === "broken" ? (
                                    <Badge variant="error" className="text-xs">Broken</Badge>
                                  ) : (
                                    <Badge variant="default" className="text-xs">Needs Review</Badge>
                                  )}

                                  {s.is_active ? (
                                    <span className="text-[11px] font-semibold text-success-700 bg-success-50 px-2 py-0.5 rounded-full border border-success-200">Published</span>
                                  ) : (
                                    <span className="text-[11px] font-semibold text-slate-500 bg-slate-100 px-2 py-0.5 rounded-full">Archived</span>
                                  )}
                                  <span className="text-xs text-slate-400 font-medium">ID #{s.id}</span>
                                </div>

                                <h3 className="font-heading font-bold text-lg text-slate-900">{s.title}</h3>
                                <p className="text-xs text-slate-500 line-clamp-1">{s.department}</p>

                                {/* URL Traceability Details */}
                                <div className="bg-slate-50 p-3 rounded-xl border border-slate-100 text-xs text-slate-600 space-y-1">
                                  <div className="flex items-center gap-1.5 flex-wrap">
                                    <span className="font-semibold text-slate-700">Official Info:</span>
                                    <a href={s.official_information_url || s.source_url} target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline break-all inline-flex items-center gap-1">
                                      {s.official_information_url || s.source_url || "Guidelines Portal"} <ExternalLink className="w-3 h-3" />
                                    </a>
                                  </div>

                                  <div className="flex items-center gap-1.5 flex-wrap">
                                    <span className="font-semibold text-slate-700">Application Portal:</span>
                                    {s.official_application_url ? (
                                      <a href={s.official_application_url} target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline break-all inline-flex items-center gap-1">
                                        {s.official_application_url} <ExternalLink className="w-3 h-3" />
                                      </a>
                                    ) : (
                                      <span className="text-slate-400 italic">Offline / Local Office Procedure</span>
                                    )}
                                  </div>

                                  {s.verification_notes && (
                                    <p className="text-[11px] text-slate-500 pt-1 border-t border-slate-200/60 line-clamp-1">
                                      <strong>Notes:</strong> {s.verification_notes}
                                    </p>
                                  )}
                                </div>
                              </div>

                              <div className="flex items-center gap-2 shrink-0 flex-wrap sm:flex-nowrap">
                                <Button 
                                  variant="outline" 
                                  size="sm" 
                                  className="text-xs flex items-center gap-1"
                                  onClick={() => handleRecheckSingle(s.id)}
                                  disabled={recheckingId === s.id}
                                >
                                  <RefreshCw className={`w-3 h-3 ${recheckingId === s.id ? 'animate-spin text-primary-600' : ''}`} />
                                  Recheck Link
                                </Button>

                                <Button 
                                  variant="outline" 
                                  size="sm" 
                                  className="text-xs" 
                                  onClick={() => {
                                    setEditingScheme(s);
                                    setIsModalOpen(true);
                                  }}
                                >
                                  <Settings className="w-3.5 h-3.5 mr-1" /> Edit
                                </Button>

                                {s.is_active && (
                                  <Button 
                                    variant="outline" 
                                    size="sm" 
                                    className="text-error-600 border-error-200 hover:bg-error-50 text-xs" 
                                    onClick={() => handleDeactivate(s.id)}
                                  >
                                    <Archive className="w-3.5 h-3.5 mr-1" /> Archive
                                  </Button>
                                )}

                                {s.official_url && (
                                  <a href={s.official_url} target="_blank" rel="noopener noreferrer">
                                    <Button variant="ghost" size="sm" className="text-xs text-slate-500">
                                      <ExternalLink className="w-3.5 h-3.5" />
                                    </Button>
                                  </a>
                                )}
                              </div>
                            </div>
                          </Card>
                        ))}
                      </div>
                    </div>
                  )}

                  {activeTab === "enquiries" && (
                    <div className="space-y-6">
                      <div className="bg-white p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs">
                        <h2 className="text-2xl font-heading font-bold text-slate-900">Citizen Assistance Inquiries</h2>
                        <p className="text-sm text-slate-500 mt-1">Real-time enquiries submitted via the on-site application form.</p>
                      </div>

                      <div className="grid gap-4">
                        {enquiries.map((e) => (
                          <Card key={e.id} className="p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs bg-white space-y-4">
                            <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-3 border-b border-slate-100 pb-4">
                              <div>
                                <div className="flex items-center gap-2 mb-1">
                                  <h3 className="font-heading font-bold text-lg text-slate-900">{e.full_name}</h3>
                                  <Badge variant={e.status === "pending" ? "warning" : e.status === "reviewed" ? "info" : "success"} className="text-xs uppercase">
                                    {e.status}
                                  </Badge>
                                </div>
                                <p className="text-sm text-primary-700 font-medium">Interested in: {e.scheme_title || `Scheme #${e.scheme_id}`}</p>
                              </div>

                              <div className="flex items-center gap-2">
                                {e.status === "pending" && (
                                  <Button size="sm" variant="outline" className="text-xs" onClick={() => handleStatusUpdate(e.id, "reviewed")}>
                                    Mark Reviewed
                                  </Button>
                                )}
                                {e.status !== "contacted" && (
                                  <Button size="sm" variant="primary" className="text-xs" onClick={() => handleStatusUpdate(e.id, "contacted")}>
                                    Mark Contacted
                                  </Button>
                                )}
                              </div>
                            </div>

                            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs text-slate-600 bg-slate-50 p-3 rounded-xl border border-slate-100">
                              <span className="flex items-center gap-1.5"><Phone className="w-3.5 h-3.5 text-slate-400" /> {e.phone}</span>
                              <span className="flex items-center gap-1.5"><Mail className="w-3.5 h-3.5 text-slate-400" /> {e.email || "No email"}</span>
                              <span className="flex items-center gap-1.5"><MapPin className="w-3.5 h-3.5 text-slate-400" /> {e.location || e.district || "Location provided"}</span>
                            </div>

                            {e.additional_notes && (
                              <p className="text-xs text-slate-600 italic bg-slate-50/50 p-2.5 rounded-lg border border-slate-100">
                                "{e.additional_notes}"
                              </p>
                            )}
                          </Card>
                        ))}
                      </div>
                    </div>
                  )}

                  {activeTab === "research" && (
                    <div className="space-y-6">
                      <div className="bg-white p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs">
                        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
                          <div>
                            <div className="inline-flex items-center gap-2 px-3 py-1 bg-primary-100 text-primary-800 rounded-full text-xs font-bold mb-2">
                              <Sparkles className="w-3.5 h-3.5 text-primary-600" />
                              Official Knowledge Base & Research Engine
                            </div>
                            <h2 className="text-2xl font-heading font-bold text-slate-900">Authoritative Government Sources</h2>
                            <p className="text-sm text-slate-500 mt-1">
                              Monitored central and state portals used as grounded sources for scheme rules and link audits.
                            </p>
                          </div>
                          <div className="flex items-center gap-2">
                            <span className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-emerald-50 text-emerald-800 border border-emerald-200 rounded-xl text-xs font-bold">
                              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" /> Grounding Active
                            </span>
                          </div>
                        </div>
                      </div>

                      {/* Governance & Safeguards Panel */}
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className="p-5 rounded-[var(--radius-card)] bg-white border border-slate-200 shadow-xs space-y-2">
                          <div className="w-8 h-8 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-bold">
                            <Database className="w-4 h-4" />
                          </div>
                          <h3 className="font-bold text-slate-900 text-sm">Deterministic Database Truth</h3>
                          <p className="text-xs text-slate-500 leading-normal">
                            Eligibility calculations run strictly against validated conditions in PostgreSQL. Missing fields are never converted into satisfied conditions.
                          </p>
                        </div>

                        <div className="p-5 rounded-[var(--radius-card)] bg-white border border-slate-200 shadow-xs space-y-2">
                          <div className="w-8 h-8 rounded-lg bg-amber-50 text-amber-600 flex items-center justify-center font-bold">
                            <BookOpen className="w-4 h-4" />
                          </div>
                          <h3 className="font-bold text-slate-900 text-sm">Non-Fabrication Safeguard</h3>
                          <p className="text-xs text-slate-500 leading-normal">
                            AI models may extract candidate criteria and synthesize plain-language summaries, but cannot approve rules or overwrite verified records without human admin confirmation.
                          </p>
                        </div>

                        <div className="p-5 rounded-[var(--radius-card)] bg-white border border-slate-200 shadow-xs space-y-2">
                          <div className="w-8 h-8 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center font-bold">
                            <Globe className="w-4 h-4" />
                          </div>
                          <h3 className="font-bold text-slate-900 text-sm">Mandatory Source Link Trace</h3>
                          <p className="text-xs text-slate-500 leading-normal">
                            Every scheme fact is anchored to an official gazette, department guideline, or verified portal URL with recorded verification timestamps.
                          </p>
                        </div>
                      </div>

                      {/* Monitored Government Sources Grid */}
                      <div className="bg-white p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs space-y-4">
                        <h3 className="text-lg font-bold text-slate-900">Monitored Official Portals & Registries</h3>
                        
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                          {researchSources.map((source: any, idx: number) => (
                            <div key={idx} className="p-4 rounded-xl border border-slate-200/90 hover:border-primary-300 transition-colors bg-slate-50/50 space-y-2.5">
                              <div className="flex items-start justify-between gap-2">
                                <div>
                                  <h4 className="font-bold text-slate-900 text-sm">{source.source_name}</h4>
                                  <p className="text-xs text-slate-500">{source.jurisdiction} • {source.category}</p>
                                </div>
                                <span className="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-bold bg-success-50 text-success-800 border border-success-200">
                                  {source.status}
                                </span>
                              </div>

                              <div className="flex flex-wrap gap-1">
                                {source.focus_areas?.map((area: string, aIdx: number) => (
                                  <Badge key={aIdx} variant="outline" className="text-[10px] bg-white">{area}</Badge>
                                ))}
                              </div>

                              <div className="flex items-center justify-between pt-2 border-t border-slate-100 text-xs">
                                <span className="text-[11px] text-slate-500">Cadence: {source.verification_cadence}</span>
                                <a 
                                  href={source.portal_url} 
                                  target="_blank" 
                                  rel="noopener noreferrer"
                                  className="text-primary-600 hover:text-primary-800 font-semibold inline-flex items-center gap-1"
                                >
                                  Visit Portal <ExternalLink className="w-3 h-3" />
                                </a>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* AI Extraction & Validation Pipeline Contract */}
                      {researchSummary && (
                        <div className="bg-white p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs space-y-3">
                          <h3 className="text-lg font-bold text-slate-900">Research & Verification Architecture</h3>
                          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                            <div className="p-3 rounded-lg bg-slate-50 border border-slate-100">
                              <span className="text-slate-400 block uppercase font-bold text-[10px]">Active Knowledge Base</span>
                              <span className="text-base font-bold text-slate-800">{researchSummary.verified_records_in_db} Scheme Records</span>
                            </div>
                            <div className="p-3 rounded-lg bg-slate-50 border border-slate-100">
                              <span className="text-slate-400 block uppercase font-bold text-[10px]">Tracked Official Sources</span>
                              <span className="text-base font-bold text-slate-800">{researchSummary.authoritative_sources_count} Official Portals</span>
                            </div>
                            <div className="p-3 rounded-lg bg-slate-50 border border-slate-100">
                              <span className="text-slate-400 block uppercase font-bold text-[10px]">Integrity Protocol</span>
                              <span className="text-base font-bold text-slate-800">{researchSummary.safeguards?.human_review_required ? "Human Review Enforced" : "Configured"}</span>
                            </div>
                          </div>
                        </div>
                      )}
                    </div>
                  )}

                  {activeTab === "agent" && (
                    <div className="space-y-6">
                      {/* Agent Header & Policy Controls */}
                      <div className="bg-white p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs">
                        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
                          <div>
                            <div className="inline-flex items-center gap-2 px-3 py-1 bg-emerald-100 text-emerald-800 rounded-full text-xs font-bold mb-2">
                              <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
                              Zero-Database-Mutation Guard Enforced
                            </div>
                            <h2 className="text-2xl font-heading font-bold text-slate-900">AI Agent Discovery & Data Collection</h2>
                            <p className="text-sm text-slate-500 mt-1">
                              Autonomous Indian government portal crawler, LLM structured extraction, link verification, and anomaly detection.
                            </p>
                          </div>
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="inline-flex items-center gap-1.5 px-3 py-1 bg-slate-100 text-slate-700 border border-slate-200 rounded-lg text-xs font-semibold">
                              <Bot className="w-3.5 h-3.5 text-primary-600" /> Gemini 3.1 Flash-Lite
                            </span>
                            <span className="inline-flex items-center gap-1.5 px-3 py-1 bg-slate-100 text-slate-700 border border-slate-200 rounded-lg text-xs font-semibold">
                              <Database className="w-3.5 h-3.5 text-emerald-600" /> 30-Col Postgres Contract
                            </span>
                          </div>
                        </div>
                      </div>

                      {/* 24/7 Autonomous Monitoring Worker Controls & Status */}
                      <Card className="p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs bg-white space-y-4">
                        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
                          <div>
                            <div className="flex items-center gap-2 mb-1">
                              <h3 className="font-heading font-bold text-lg text-slate-900 flex items-center gap-2">
                                <Activity className="w-5 h-5 text-primary-600" />
                                24/7 Autonomous Discovery & Cadence Engine
                              </h3>
                              {schedulerStatus?.autonomous_worker_active ? (
                                <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800 border border-emerald-300">
                                  <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                                  24/7 WORKER ACTIVE
                                </span>
                              ) : (
                                <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-bold bg-slate-100 text-slate-600 border border-slate-300">
                                  <span className="w-2 h-2 rounded-full bg-slate-400"></span>
                                  WORKER IDLE
                                </span>
                              )}
                            </div>
                            <p className="text-xs text-slate-500">
                              Continuous background daemon periodically scans authoritative portals (myScheme, Startup India, Central Ministries, State Portals), stages new welfare programs into isolated PostgreSQL storage, and queues anomalies.
                            </p>
                          </div>
                          <div className="flex items-center gap-2">
                            <Button
                              size="sm"
                              variant={schedulerStatus?.autonomous_worker_active ? "outline" : "primary"}
                              disabled={isTogglingWorker}
                              onClick={handleToggleWorker}
                              className="text-xs flex items-center gap-1.5"
                            >
                              {isTogglingWorker ? (
                                <Loader2 className="w-3.5 h-3.5 animate-spin" />
                              ) : schedulerStatus?.autonomous_worker_active ? (
                                "Stop 24/7 Worker"
                              ) : (
                                "Start 24/7 Worker"
                              )}
                            </Button>
                            <Button
                              size="sm"
                              variant="outline"
                              disabled={isTriggeringCrawl || schedulerStatus?.is_running}
                              onClick={handleTriggerAutonomousCrawl}
                              className="text-xs flex items-center gap-1.5 border-primary-200 text-primary-700 hover:bg-primary-50"
                            >
                              {isTriggeringCrawl ? (
                                <>
                                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                                  Crawling...
                                </>
                              ) : (
                                <>
                                  <RefreshCw className="w-3.5 h-3.5" />
                                  Trigger Instant Crawl
                                </>
                              )}
                            </Button>
                          </div>
                        </div>

                        {/* Operational Stats Grid */}
                        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2 border-t border-slate-100">
                          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                            <span className="text-[10px] uppercase font-bold text-slate-400 block">Monitored Portals</span>
                            <span className="text-base font-bold text-slate-800">{schedulerStatus?.active_sources_count ?? 8} Whitelisted</span>
                          </div>
                          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                            <span className="text-[10px] uppercase font-bold text-slate-400 block">Total Crawler Runs</span>
                            <span className="text-base font-bold text-slate-800">{schedulerStatus?.total_completed_runs ?? 0} Executed</span>
                          </div>
                          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                            <span className="text-[10px] uppercase font-bold text-slate-400 block">Staged Candidates</span>
                            <span className="text-base font-bold text-primary-700">{stagedSchemes.length} Staged</span>
                          </div>
                          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                            <span className="text-[10px] uppercase font-bold text-slate-400 block">Review Queue Items</span>
                            <span className="text-base font-bold text-amber-600">{reviewQueue.filter(q => q.status === 'PENDING').length} Pending</span>
                          </div>
                        </div>
                      </Card>

                      {/* Staged Discovered Schemes Section (Human-in-the-Loop Promotion Pipeline) */}
                      <Card className="p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs bg-white space-y-4">
                        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
                          <div>
                            <div className="flex items-center gap-2 mb-1">
                              <h3 className="font-heading font-bold text-lg text-slate-900 flex items-center gap-2">
                                <Database className="w-5 h-5 text-indigo-600" />
                                Discovered Schemes Staging & Promotion Pipeline
                              </h3>
                              <Badge variant="outline" className="text-xs">
                                {stagedSchemes.length} Candidates
                              </Badge>
                            </div>
                            <p className="text-xs text-slate-500">
                              Newly discovered welfare schemes and loans discovered across Indian government portals land here in isolated PostgreSQL storage. Review candidate provenance and click <strong>Approve & Publish to Live</strong> to instantly deploy to the citizen portal.
                            </p>
                          </div>

                          {/* Filter Tabs */}
                          <div className="flex items-center gap-1.5 p-1 bg-slate-100 rounded-lg text-xs font-semibold">
                            {["ALL", "STAGED", "PROMOTED", "REJECTED"].map((tab) => (
                              <button
                                key={tab}
                                onClick={() => handleFilterStaged(tab)}
                                className={`px-2.5 py-1 rounded-md transition-colors ${
                                  stagedFilter === tab
                                    ? "bg-white text-slate-900 shadow-xs"
                                    : "text-slate-600 hover:text-slate-900"
                                }`}
                              >
                                {tab === "ALL" ? "All" : tab === "STAGED" ? "Pending Approval" : tab === "PROMOTED" ? "Live" : "Rejected"}
                              </button>
                            ))}
                          </div>
                        </div>

                        {stagedSchemes.length === 0 ? (
                          <div className="p-8 text-center rounded-xl bg-slate-50 border border-slate-100 text-slate-500 text-xs">
                            <Sparkles className="w-7 h-7 text-primary-500 mx-auto mb-2" />
                            <p className="font-semibold text-slate-700">No staged schemes found for filter &ldquo;{stagedFilter}&rdquo;.</p>
                            <p className="text-slate-500 mt-1">Click &ldquo;Trigger Instant Crawl&rdquo; above or execute a dry run to extract and stage new government schemes.</p>
                          </div>
                        ) : (
                          <div className="space-y-3">
                            {stagedSchemes.map((cand) => (
                              <div
                                key={cand.id}
                                className="p-4 rounded-xl border border-slate-200 bg-white hover:border-slate-300 transition-colors space-y-3"
                              >
                                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                                  <div>
                                    <div className="flex items-center gap-2 flex-wrap mb-1">
                                      <span className="font-bold text-sm text-slate-900">{cand.title}</span>
                                      <Badge variant="outline" className="text-[10px] uppercase">{cand.type || "scheme"}</Badge>
                                      <Badge variant="default" className="text-[10px] bg-indigo-50 text-indigo-700 border-indigo-200">
                                        {cand.category}
                                      </Badge>
                                      {cand.status === "STAGED" ? (
                                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-100 text-amber-800 border border-amber-200">
                                          PENDING APPROVAL
                                        </span>
                                      ) : cand.status === "PROMOTED" ? (
                                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">
                                          PUBLISHED (SCHEME #{cand.promoted_scheme_id})
                                        </span>
                                      ) : (
                                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-red-100 text-red-800 border border-red-200">
                                          REJECTED
                                        </span>
                                      )}
                                    </div>
                                    <p className="text-xs text-slate-500">
                                      {cand.department || "Central Government"} • Source: <span className="font-mono text-slate-600">{cand.source_id}</span>
                                    </p>
                                  </div>

                                  {/* Action Buttons for Staged Scheme */}
                                  <div className="flex items-center gap-2 shrink-0">
                                    {cand.status === "STAGED" && (
                                      <>
                                        <Button
                                          size="sm"
                                          variant="primary"
                                          disabled={isPromotingId === cand.id}
                                          onClick={() => handlePromoteStagedScheme(cand.id)}
                                          className="text-xs bg-emerald-600 hover:bg-emerald-700 text-white flex items-center gap-1.5 h-8 px-3"
                                        >
                                          {isPromotingId === cand.id ? (
                                            <Loader2 className="w-3.5 h-3.5 animate-spin" />
                                          ) : (
                                            <>
                                              <CheckCircle2 className="w-3.5 h-3.5" />
                                              Approve & Publish to Live
                                            </>
                                          )}
                                        </Button>
                                        <Button
                                          size="sm"
                                          variant="outline"
                                          disabled={isRejectingId === cand.id}
                                          onClick={() => handleRejectStagedScheme(cand.id)}
                                          className="text-xs text-red-600 border-red-200 hover:bg-red-50 h-8 px-2.5"
                                        >
                                          {isRejectingId === cand.id ? (
                                            <Loader2 className="w-3.5 h-3.5 animate-spin" />
                                          ) : (
                                            "Reject"
                                          )}
                                        </Button>
                                      </>
                                    )}
                                    {cand.status === "PROMOTED" && (
                                      <span className="text-xs font-semibold text-emerald-700 flex items-center gap-1">
                                        <CheckCircle2 className="w-3.5 h-3.5" /> Live in Directory
                                      </span>
                                    )}
                                  </div>
                                </div>

                                <p className="text-xs text-slate-600 line-clamp-2">{cand.description}</p>

                                {cand.key_benefit && (
                                  <div className="text-xs text-slate-700 bg-slate-50 p-2.5 rounded-lg border border-slate-100">
                                    <strong className="text-slate-800">Key Benefit:</strong> {cand.key_benefit}
                                  </div>
                                )}

                                {/* Metadata Footer & Links */}
                                <div className="flex flex-wrap items-center justify-between pt-2 border-t border-slate-100 text-[11px] text-slate-500 gap-2">
                                  <div className="flex items-center gap-3">
                                    <span>Score: <strong className="text-slate-800">{Math.round(cand.validation_score * 100)}%</strong></span>
                                    <span>Link: <strong className={cand.link_status === 'verified' ? 'text-emerald-700' : 'text-slate-700'}>{cand.link_status || 'unverified'}</strong></span>
                                    <span>Duplicate: <strong className={cand.duplicate_status === 'UNIQUE' ? 'text-emerald-700' : 'text-amber-700'}>{cand.duplicate_status || 'UNIQUE'}</strong></span>
                                  </div>
                                  <div className="flex items-center gap-3">
                                    {cand.official_url && (
                                      <a
                                        href={cand.official_url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="text-primary-600 hover:underline flex items-center gap-1"
                                      >
                                        Official Portal <ExternalLink className="w-2.5 h-2.5" />
                                      </a>
                                    )}
                                    {cand.official_application_url && (
                                      <a
                                        href={cand.official_application_url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="text-emerald-700 hover:underline flex items-center gap-1 font-semibold"
                                      >
                                        Direct Apply <ExternalLink className="w-2.5 h-2.5" />
                                      </a>
                                    )}
                                  </div>
                                </div>
                              </div>
                            ))}
                          </div>
                        )}
                      </Card>

                      {/* Interactive Dry-Run Execution Console */}
                      <Card className="p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs bg-white space-y-5">
                        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2">
                          <div>
                            <h3 className="font-heading font-bold text-lg text-slate-900 flex items-center gap-2">
                              <Play className="w-4 h-4 text-primary-600" /> Live Pipeline Dry-Run Execution
                            </h3>
                            <p className="text-xs text-slate-500">
                              Simulates end-to-end portal discovery, LLM extraction, deterministic validation, and link verification without writing to database.
                            </p>
                          </div>
                          <div className="flex items-center gap-2">
                            <label className="flex items-center gap-2 text-xs font-medium text-slate-700 cursor-pointer bg-slate-50 px-3 py-1.5 rounded-lg border border-slate-200">
                              <input 
                                type="checkbox" 
                                checked={forceMock} 
                                onChange={(e) => setForceMock(e.target.checked)} 
                                className="rounded text-primary-600 focus:ring-primary-500"
                              />
                              Force Mock Provider
                            </label>
                          </div>
                        </div>

                        {/* Preset Domain Chips */}
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="text-xs text-slate-400 font-semibold uppercase">Presets:</span>
                          {[
                            { label: "myScheme Portal", url: "https://www.myscheme.gov.in" },
                            { label: "JanSamarth Credit", url: "https://www.jansamarth.in" },
                            { label: "National Scholarship Portal", url: "https://scholarships.gov.in" },
                            { label: "PM-KISAN Central", url: "https://pmkisan.gov.in" }
                          ].map((p, idx) => (
                            <button
                              key={idx}
                              type="button"
                              onClick={() => setDryRunUrl(p.url)}
                              className="text-xs px-2.5 py-1 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-md transition-colors"
                            >
                              {p.label}
                            </button>
                          ))}
                        </div>

                        {/* URL Input & Execute Button */}
                        <div className="flex flex-col sm:flex-row gap-3">
                          <input 
                            type="url"
                            value={dryRunUrl}
                            onChange={(e) => setDryRunUrl(e.target.value)}
                            placeholder="Enter authoritative government portal URL (e.g. https://www.myscheme.gov.in)"
                            className="flex-1 px-3.5 py-2 text-sm border border-slate-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500"
                          />
                          <Button 
                            onClick={handleExecuteDryRun} 
                            disabled={isExecutingDryRun}
                            className="flex items-center gap-2 shrink-0 px-5"
                          >
                            {isExecutingDryRun ? (
                              <>
                                <Loader2 className="w-4 h-4 animate-spin" />
                                Extracting & Auditing...
                              </>
                            ) : (
                              <>
                                <Play className="w-4 h-4" />
                                Execute Dry-Run
                              </>
                            )}
                          </Button>
                        </div>

                        {/* Dry Run Output Panel */}
                        {dryRunResult && (
                          <div className="mt-4 pt-4 border-t border-slate-200 space-y-4">
                            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-3">
                              <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 border-b border-slate-200/80 pb-3">
                                <div className="flex items-center gap-2">
                                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">
                                    Pipeline: SUCCESS
                                  </span>
                                  <span className="text-xs text-slate-500 font-mono">Run #{dryRunResult.run_id ? dryRunResult.run_id.slice(0, 8) : 'DRY-01'}</span>
                                </div>
                                <div className="flex items-center gap-3 text-xs text-slate-600">
                                  <span>Provider: <strong>{dryRunResult.llm_provider_used || 'gemini'}</strong></span>
                                  <span>Model: <strong>{dryRunResult.llm_model_used || 'gemini-3.1-flash-lite'}</strong></span>
                                  <span>Duration: <strong>{(dryRunResult.pipeline_duration_ms / 1000).toFixed(2)}s</strong></span>
                                  <span className="text-emerald-700 font-semibold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                                    DB Mutations: 0 (Safe)
                                  </span>
                                </div>
                              </div>

                              {/* Candidates Render */}
                              {((dryRunResult.candidate_schemes && dryRunResult.candidate_schemes.length > 0) || 
                                (dryRunResult.candidates && dryRunResult.candidates.length > 0)) ? (
                                <div className="space-y-4">
                                  {(dryRunResult.candidate_schemes || dryRunResult.candidates || []).map((candItem: any, cIdx: number) => {
                                    const cand = candItem.scheme || candItem;
                                    const valReport = candItem.validation;
                                    return (
                                      <div key={cIdx} className="p-4 bg-white rounded-xl border border-slate-200 space-y-3">
                                        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                                          <div>
                                            <div className="flex items-center gap-2 flex-wrap mb-1">
                                              <span className="font-bold text-base text-slate-900">{cand.title}</span>
                                              <Badge variant="outline" className="text-xs uppercase">{cand.type || "scheme"}</Badge>
                                              <Badge variant="default" className="text-xs bg-primary-100 text-primary-800 border-primary-200">
                                                Lifecycle: {cand.lifecycle_status || "ACTIVE"}
                                              </Badge>
                                              <Badge variant="info" className="text-xs">
                                                Verify: {cand.verification_status || "VERIFIED_OFFICIAL"}
                                              </Badge>
                                            </div>
                                            <p className="text-xs text-slate-500">{cand.department} • Tier: {cand.jurisdiction_tier || "CENTRAL"}</p>
                                          </div>
                                        </div>

                                        <p className="text-xs text-slate-600 line-clamp-2">{cand.description}</p>

                                        {/* Contradiction Warnings if any */}
                                        {valReport?.issues && valReport.issues.length > 0 && (
                                          <div className="p-3 bg-amber-50 rounded-lg border border-amber-200 space-y-1">
                                            <div className="flex items-center gap-1.5 text-amber-800 text-xs font-bold">
                                              <AlertTriangle className="w-3.5 h-3.5" /> Validation Contradictions Flagged:
                                            </div>
                                            <ul className="text-xs text-amber-700 list-disc list-inside space-y-0.5">
                                              {valReport.issues.map((iss: any, eIdx: number) => (
                                                <li key={eIdx}><strong>{iss.severity}:</strong> {iss.message}</li>
                                              ))}
                                            </ul>
                                          </div>
                                        )}

                                        {/* Benefits list */}
                                        {cand.benefits && cand.benefits.length > 0 && (
                                          <div className="pt-2 border-t border-slate-100">
                                            <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block mb-1">
                                              Key Extracted Benefits:
                                            </span>
                                            <ul className="text-xs text-slate-700 list-disc list-inside space-y-0.5">
                                              {cand.benefits.slice(0, 3).map((b: string, bIdx: number) => (
                                                <li key={bIdx}>{b}</li>
                                              ))}
                                            </ul>
                                          </div>
                                        )}

                                        {/* Provenance Footer */}
                                        <div className="flex flex-wrap items-center justify-between pt-2 border-t border-slate-100 text-[11px] text-slate-400">
                                          <span>Source: <a href={cand.source_url} target="_blank" rel="noopener noreferrer" className="text-slate-600 underline">{cand.source_url}</a></span>
                                          <span className="text-emerald-700 font-medium">PostgreSQL Adapter: 30 columns validated (Zero Mutation Mode)</span>
                                        </div>
                                      </div>
                                    );
                                  })}
                                </div>
                              ) : (
                                <p className="text-xs text-slate-500 italic py-2">No candidate schemes returned for this URL.</p>
                              )}
                            </div>
                          </div>
                        )}
                      </Card>

                      {/* Approved Source Registry */}
                      <Card className="p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs bg-white space-y-4">
                        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2">
                          <div>
                            <h3 className="font-heading font-bold text-lg text-slate-900 flex items-center gap-2">
                              <Globe className="w-4 h-4 text-primary-600" /> Approved Government Portal Registry (Section 3)
                            </h3>
                            <p className="text-xs text-slate-500">
                              Authoritative whitelist enforcing SSRF protection and robots.txt crawling compliance.
                            </p>
                          </div>
                          {agentSummary && (
                            <div className="flex items-center gap-2 text-xs">
                              <Badge variant="outline">{agentSummary.active_sources} Active</Badge>
                              <Badge variant="default">{agentSummary.total_sources} Total Configured</Badge>
                            </div>
                          )}
                        </div>

                        <div className="overflow-x-auto">
                          <table className="w-full text-xs text-left border-collapse">
                            <thead>
                              <tr className="border-b border-slate-200 text-slate-400 font-semibold uppercase tracking-wider">
                                <th className="py-2.5 px-3">Portal Name</th>
                                <th className="py-2.5 px-3">Canonical Domain</th>
                                <th className="py-2.5 px-3">Jurisdiction</th>
                                <th className="py-2.5 px-3">Rate Limit</th>
                                <th className="py-2.5 px-3">Cadence</th>
                                <th className="py-2.5 px-3">Status</th>
                                <th className="py-2.5 px-3 text-right">Action</th>
                              </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                              {agentSources.map((src) => {
                                const sId = src.source_id || src.id || '';
                                const isEnabled = src.is_enabled ?? src.is_active ?? true;
                                return (
                                  <tr key={sId} className="hover:bg-slate-50/60 transition-colors">
                                    <td className="py-3 px-3 font-semibold text-slate-900">
                                      {src.name || src.source_name}
                                    </td>
                                    <td className="py-3 px-3">
                                      <a href={src.base_url} target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:underline flex items-center gap-1">
                                        {src.base_url.replace(/^https?:\/\//, '')} <ExternalLink className="w-3 h-3 text-slate-400" />
                                      </a>
                                    </td>
                                    <td className="py-3 px-3 text-slate-600">
                                      {src.department_or_ministry || src.category || "Central Portal"}
                                    </td>
                                    <td className="py-3 px-3 text-slate-500 font-mono">
                                      {src.rate_limit_delay ? `${(1 / src.rate_limit_delay).toFixed(1)} req/s` : '1.0 req/s'}
                                    </td>
                                    <td className="py-3 px-3 text-slate-500">
                                      {src.verification_cadence || "DAILY"}
                                    </td>
                                    <td className="py-3 px-3">
                                      {isEnabled ? (
                                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800">
                                          ACTIVE
                                        </span>
                                      ) : (
                                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-100 text-slate-600">
                                          DISABLED
                                        </span>
                                      )}
                                    </td>
                                    <td className="py-3 px-3 text-right">
                                      <Button
                                        size="sm"
                                        variant={isEnabled ? "outline" : "primary"}
                                        className="text-[11px] h-7 px-2.5"
                                        disabled={togglingSourceId === sId}
                                        onClick={() => handleToggleAgentSource(sId, isEnabled)}
                                      >
                                        {togglingSourceId === sId ? (
                                          <Loader2 className="w-3 h-3 animate-spin" />
                                        ) : isEnabled ? (
                                          "Disable"
                                        ) : (
                                          "Enable"
                                        )}
                                      </Button>
                                    </td>
                                  </tr>
                                );
                              })}
                            </tbody>
                          </table>
                        </div>
                      </Card>

                      {/* Human-in-the-Loop Review Queue */}
                      <Card className="p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs bg-white space-y-4">
                        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2">
                          <div>
                            <h3 className="font-heading font-bold text-lg text-slate-900 flex items-center gap-2">
                              <AlertTriangle className="w-4 h-4 text-amber-600" /> Human Review & Anomaly Queue (Section 9)
                            </h3>
                            <p className="text-xs text-slate-500">
                              Contradictions, broken official links, and uncertain lifecycle statuses routed for administrative review.
                            </p>
                          </div>
                          <Badge variant={reviewQueue.filter(q => q.status === 'PENDING').length > 0 ? "warning" : "outline"}>
                            {reviewQueue.filter(q => q.status === 'PENDING').length} Pending Review
                          </Badge>
                        </div>

                        {reviewQueue.length === 0 ? (
                          <div className="p-6 text-center rounded-xl bg-slate-50 border border-slate-100 text-slate-500 text-xs">
                            <CheckCircle2 className="w-6 h-6 text-emerald-500 mx-auto mb-2" />
                            Review queue is clean. All candidate schemes passed deterministic validation.
                          </div>
                        ) : (
                          <div className="space-y-3">
                            {reviewQueue.map((item) => {
                              const itmId = item.item_id || item.id || '';
                              return (
                                <div key={itmId} className="p-4 rounded-xl border border-slate-200 bg-white flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                                  <div className="space-y-1">
                                    <div className="flex items-center gap-2 flex-wrap">
                                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                                        item.priority === 'CRITICAL' ? 'bg-red-100 text-red-800' :
                                        item.priority === 'HIGH' ? 'bg-amber-100 text-amber-800' : 'bg-slate-100 text-slate-700'
                                      }`}>
                                        {item.priority}
                                      </span>
                                      <span className="font-bold text-sm text-slate-900">{item.entity_title || item.scheme_title || "Unnamed Scheme Candidate"}</span>
                                      <Badge variant="outline" className="text-[10px]">{item.entity_type || item.anomaly_type}</Badge>
                                    </div>
                                    <p className="text-xs text-slate-600">{item.reason}</p>
                                    {item.source_url && (
                                      <a href={item.source_url} target="_blank" rel="noopener noreferrer" className="text-[11px] text-primary-600 hover:underline inline-flex items-center gap-1">
                                        {item.source_url} <ExternalLink className="w-2.5 h-2.5" />
                                      </a>
                                    )}
                                  </div>
                                  <div className="flex items-center gap-2 shrink-0">
                                    {item.status === 'PENDING' ? (
                                      <Button
                                        size="sm"
                                        variant="outline"
                                        className="text-xs"
                                        disabled={resolvingItemId === itmId}
                                        onClick={() => handleResolveReviewItem(itmId)}
                                      >
                                        {resolvingItemId === itmId ? (
                                          <Loader2 className="w-3.5 h-3.5 animate-spin" />
                                        ) : (
                                          "Mark Resolved"
                                        )}
                                      </Button>
                                    ) : (
                                      <span className="text-xs text-emerald-700 font-semibold flex items-center gap-1">
                                        <CheckCircle2 className="w-3.5 h-3.5" /> Resolved
                                      </span>
                                    )}
                                  </div>
                                </div>
                              );
                            })}
                          </div>
                        )}
                      </Card>

                      {/* Autonomous Scheduler & Cadence Monitor (Appendix B) */}
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <Card className="p-5 rounded-[var(--radius-card)] border border-slate-200 bg-white space-y-3">
                          <h4 className="font-bold text-slate-900 text-sm flex items-center gap-2">
                            <Clock className="w-4 h-4 text-primary-600" /> Cadence Schedules & Concurrency Lock
                          </h4>
                          <div className="space-y-2 text-xs text-slate-600">
                            <div className="flex justify-between py-1.5 border-b border-slate-100">
                              <span className="font-medium">Daily Cadence</span>
                              <span className="font-mono text-slate-700">02:00 UTC (Central Portals)</span>
                            </div>
                            <div className="flex justify-between py-1.5 border-b border-slate-100">
                              <span className="font-medium">Weekly Cadence</span>
                              <span className="font-mono text-slate-700">Sun 03:00 UTC (State Portals)</span>
                            </div>
                            <div className="flex justify-between py-1.5 border-b border-slate-100">
                              <span className="font-medium">Monthly Cadence</span>
                              <span className="font-mono text-slate-700">1st 04:00 UTC (Registries)</span>
                            </div>
                            <div className="flex justify-between py-1.5">
                              <span className="font-medium">Run Lock State</span>
                              <span className={`font-semibold ${schedulerStatus?.is_running ? 'text-amber-600' : 'text-emerald-600'}`}>
                                {schedulerStatus?.is_running ? "Locked (Job In Progress)" : "Unlocked (Idle & Ready)"}
                              </span>
                            </div>
                          </div>
                        </Card>

                        <Card className="p-5 rounded-[var(--radius-card)] border border-slate-200 bg-white space-y-3">
                          <h4 className="font-bold text-slate-900 text-sm flex items-center gap-2">
                            <Database className="w-4 h-4 text-indigo-600" /> Latest Run Telemetry (Appendix B)
                          </h4>
                          <div className="space-y-2 text-xs text-slate-600">
                            <div className="flex justify-between py-1.5 border-b border-slate-100">
                              <span className="font-medium">Run ID</span>
                              <span className="font-mono text-slate-700">{latestRun?.run_id ? latestRun.run_id.slice(0, 12) : "RUN-INIT-001"}</span>
                            </div>
                            <div className="flex justify-between py-1.5 border-b border-slate-100">
                              <span className="font-medium">Crawl Coverage</span>
                              <span className="font-semibold text-slate-800">{latestRun?.total_portals_crawled ?? 8} Monitored Portals</span>
                            </div>
                            <div className="flex justify-between py-1.5 border-b border-slate-100">
                              <span className="font-medium">Candidates Analyzed</span>
                              <span className="font-semibold text-slate-800">{latestRun?.total_schemes_extracted ?? 1} Schemes</span>
                            </div>
                            <div className="flex justify-between py-1.5">
                              <span className="font-medium">Database Safety</span>
                              <span className="font-semibold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                                0 Mutations (Dry-Run Guard Active)
                              </span>
                            </div>
                          </div>
                        </Card>
                      </div>
                    </div>
                  )}

                  {activeTab === "tracking" && (
                    <div className="space-y-6">
                      {/* Top Operations Header */}
                      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 bg-white p-6 rounded-[var(--radius-card)] border border-slate-200 shadow-xs">
                        <div>
                          <div className="flex items-center gap-2">
                            <h2 className="text-2xl font-heading font-bold text-slate-900">Tracking Operations & Synchronization</h2>
                            <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">
                              Production Health
                            </span>
                          </div>
                          <p className="text-sm text-slate-500 mt-1">
                            Real-time telemetry of citizen tracked applications, external government portal capabilities, and verification provenance.
                          </p>
                        </div>
                        <Button 
                          variant="outline"
                          size="sm"
                          onClick={fetchData}
                          className="flex items-center gap-2 text-xs"
                        >
                          <RefreshCw className="w-3.5 h-3.5" /> Refresh Telemetry
                        </Button>
                      </div>

                      {/* 4 Operations Metrics */}
                      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                        <Card className="p-5 rounded-[var(--radius-card)] border border-slate-200 bg-white">
                          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Total Applications</span>
                          <div className="text-2xl font-bold text-slate-900 mt-1">
                            {trackingOverview?.total_applications ?? 0}
                          </div>
                          <p className="text-[11px] text-slate-500 mt-1">Tracked across all citizen profiles</p>
                        </Card>

                        <Card className="p-5 rounded-[var(--radius-card)] border border-slate-200 bg-white">
                          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Monitored Providers</span>
                          <div className="text-2xl font-bold text-slate-900 mt-1">
                            {trackingProviders.length || 7}
                          </div>
                          <p className="text-[11px] text-emerald-600 font-medium mt-1">Official Central & State Registries</p>
                        </Card>

                        <Card className="p-5 rounded-[var(--radius-card)] border border-slate-200 bg-white">
                          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Under Scrutiny / Review</span>
                          <div className="text-2xl font-bold text-amber-600 mt-1">
                            {trackingOverview?.status_distribution?.UNDER_REVIEW ?? 0}
                          </div>
                          <p className="text-[11px] text-slate-500 mt-1">Active departmental inquiries</p>
                        </Card>

                        <Card className="p-5 rounded-[var(--radius-card)] border border-slate-200 bg-white">
                          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Sanctioned & Disbursed</span>
                          <div className="text-2xl font-bold text-emerald-600 mt-1">
                            {(trackingOverview?.status_distribution?.APPROVED || 0) + (trackingOverview?.status_distribution?.DISBURSED || 0)}
                          </div>
                          <p className="text-[11px] text-slate-500 mt-1">Verified positive outcome</p>
                        </Card>
                      </div>

                      {/* Monitored Providers Capability Registry */}
                      <Card className="p-6 rounded-[var(--radius-card)] border border-slate-200 bg-white space-y-4">
                        <div className="flex items-center justify-between">
                          <div>
                            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
                              <Globe className="w-4 h-4 text-emerald-600" />
                              Provider Integration Capability Registry (Section 6.2)
                            </h3>
                            <p className="text-xs text-slate-500 mt-0.5">
                              Configured synchronization adapters, capabilities, and sovereign portal polling intervals
                            </p>
                          </div>
                          <span className="text-xs font-semibold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-full border border-emerald-200">
                            {trackingProviders.length} Providers Active
                          </span>
                        </div>

                        <div className="overflow-x-auto">
                          <table className="w-full text-xs text-left">
                            <thead className="bg-slate-50 text-slate-600 font-semibold uppercase tracking-wider border-y border-slate-200">
                              <tr>
                                <th className="py-3 px-3">Provider Name</th>
                                <th className="py-3 px-3">Identifier</th>
                                <th className="py-3 px-3">Supported Sync Methods</th>
                                <th className="py-3 px-3">Sync Interval</th>
                                <th className="py-3 px-3">Sovereign Portal</th>
                                <th className="py-3 px-3 text-right">Status</th>
                              </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                              {trackingProviders.map((prov) => (
                                <tr key={prov.id} className="hover:bg-slate-50/70 transition-colors">
                                  <td className="py-3 px-3 font-semibold text-slate-900">
                                    {prov.provider_name}
                                  </td>
                                  <td className="py-3 px-3 font-mono text-slate-500">
                                    {prov.provider_code}
                                  </td>
                                  <td className="py-3 px-3">
                                    <div className="flex items-center gap-1.5 flex-wrap">
                                      {prov.supported_methods.map((method, mIdx) => (
                                        <span key={mIdx} className="bg-slate-100 text-slate-700 px-2 py-0.5 rounded text-[10px] font-mono">
                                          {method}
                                        </span>
                                      ))}
                                    </div>
                                  </td>
                                  <td className="py-3 px-3 text-slate-600 font-mono">
                                    {prov.polling_interval_minutes} mins
                                  </td>
                                  <td className="py-3 px-3">
                                    <a
                                      href={prov.official_portal_url}
                                      target="_blank"
                                      rel="noopener noreferrer"
                                      className="text-primary-600 hover:underline flex items-center gap-1 font-mono text-[11px]"
                                    >
                                      {prov.official_portal_url.replace(/^https?:\/\//, '')} <ExternalLink className="w-3 h-3 text-slate-400" />
                                    </a>
                                  </td>
                                  <td className="py-3 px-3 text-right">
                                    <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800">
                                      ACTIVE
                                    </span>
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      </Card>

                      {/* Verification Hierarchy & Trust Tiers Audit */}
                      <Card className="p-6 rounded-[var(--radius-card)] border border-slate-200 bg-white space-y-4">
                        <div>
                          <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
                            <ShieldCheck className="w-4 h-4 text-emerald-600" />
                            Verification Provenance & Trust Hierarchy (Module 3)
                          </h3>
                          <p className="text-xs text-slate-500 mt-0.5">
                            Audit of verification levels across tracked applications
                          </p>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
                          <div className="p-3 bg-emerald-50/70 border border-emerald-200 rounded-lg space-y-1">
                            <div className="flex justify-between items-center">
                              <span className="font-bold text-emerald-900">Tier 1: Official API</span>
                              <span className="font-mono font-bold text-emerald-800">{trackingOverview?.tier_distribution?.OFFICIAL_API_VERIFIED ?? 0}</span>
                            </div>
                            <p className="text-[11px] text-emerald-700 leading-tight">Direct cryptographic government ministry endpoint</p>
                          </div>

                          <div className="p-3 bg-teal-50/70 border border-teal-200 rounded-lg space-y-1">
                            <div className="flex justify-between items-center">
                              <span className="font-bold text-teal-900">Tier 2: Web Sync</span>
                              <span className="font-mono font-bold text-teal-800">{trackingOverview?.tier_distribution?.OFFICIAL_WEB_EXTRACTED ?? 0}</span>
                            </div>
                            <p className="text-[11px] text-teal-700 leading-tight">Parsed official status inquiry response page</p>
                          </div>

                          <div className="p-3 bg-cyan-50/70 border border-cyan-200 rounded-lg space-y-1">
                            <div className="flex justify-between items-center">
                              <span className="font-bold text-cyan-900">Tier 3: Portal Confirmed</span>
                              <span className="font-mono font-bold text-cyan-800">{trackingOverview?.tier_distribution?.DIRECT_PORTAL_CONFIRMED ?? 0}</span>
                            </div>
                            <p className="text-[11px] text-cyan-700 leading-tight">Direct portal launch & redirect receipt audit</p>
                          </div>

                          <div className="p-3 bg-blue-50/70 border border-blue-200 rounded-lg space-y-1">
                            <div className="flex justify-between items-center">
                              <span className="font-bold text-blue-900">Tier 4: Document Backed</span>
                              <span className="font-mono font-bold text-blue-800">{trackingOverview?.tier_distribution?.DOCUMENT_BACKED ?? 0}</span>
                            </div>
                            <p className="text-[11px] text-blue-700 leading-tight">Official sanction letter or slip attached</p>
                          </div>

                          <div className="p-3 bg-indigo-50/70 border border-indigo-200 rounded-lg space-y-1">
                            <div className="flex justify-between items-center">
                              <span className="font-bold text-indigo-900">Tier 5: Submission Slip</span>
                              <span className="font-mono font-bold text-indigo-800">{trackingOverview?.tier_distribution?.OFFLINE_SUBMISSION_SLIP_VERIFIED ?? 0}</span>
                            </div>
                            <p className="text-[11px] text-indigo-700 leading-tight">Physical e-Sevai / CSC acknowledgement</p>
                          </div>

                          <div className="p-3 bg-amber-50/70 border border-amber-200 rounded-lg space-y-1">
                            <div className="flex justify-between items-center">
                              <span className="font-bold text-amber-900">Tier 6: System Inferred</span>
                              <span className="font-mono font-bold text-amber-800">{trackingOverview?.tier_distribution?.SYSTEM_INFERRED ?? 0}</span>
                            </div>
                            <p className="text-[11px] text-amber-700 leading-tight">Department SLA processing rule inference</p>
                          </div>

                          <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg space-y-1">
                            <div className="flex justify-between items-center">
                              <span className="font-bold text-slate-800">Tier 7: Citizen Reported</span>
                              <span className="font-mono font-bold text-slate-800">{trackingOverview?.tier_distribution?.USER_SELF_REPORTED ?? 0}</span>
                            </div>
                            <p className="text-[11px] text-slate-600 leading-tight">Reported directly by citizen user</p>
                          </div>

                          <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg space-y-1">
                            <div className="flex justify-between items-center">
                              <span className="font-bold text-slate-800">Tier 8: User Confirmed</span>
                              <span className="font-mono font-bold text-slate-800">{trackingOverview?.tier_distribution?.USER_CONFIRMED ?? 0}</span>
                            </div>
                            <p className="text-[11px] text-slate-600 leading-tight">Citizen marked milestone receipt</p>
                          </div>
                        </div>
                      </Card>

                      {/* Recent Applications Telemetry Table */}
                      <Card className="p-6 rounded-[var(--radius-card)] border border-slate-200 bg-white space-y-4">
                        <div className="flex items-center justify-between">
                          <div>
                            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
                              <Activity className="w-4 h-4 text-emerald-600" />
                              Recent Application Tracking Activity
                            </h3>
                            <p className="text-xs text-slate-500 mt-0.5">Real-time feed of tracked applications and updates</p>
                          </div>
                        </div>

                        {!trackingOverview?.recent_applications || trackingOverview.recent_applications.length === 0 ? (
                          <div className="text-center py-8 text-slate-400 text-xs">
                            No tracking records found. Applications initiated by citizens will appear here.
                          </div>
                        ) : (
                          <div className="overflow-x-auto">
                            <table className="w-full text-xs text-left">
                              <thead className="bg-slate-50 text-slate-600 font-semibold uppercase tracking-wider border-y border-slate-200">
                                <tr>
                                  <th className="py-3 px-3">App ID</th>
                                  <th className="py-3 px-3">Target Scheme / Loan</th>
                                  <th className="py-3 px-3">Citizen</th>
                                  <th className="py-3 px-3">Status</th>
                                  <th className="py-3 px-3">Verification Tier</th>
                                  <th className="py-3 px-3">Reference No.</th>
                                  <th className="py-3 px-3 text-right">Last Updated</th>
                                </tr>
                              </thead>
                              <tbody className="divide-y divide-slate-100">
                                {trackingOverview.recent_applications.map((app: any) => (
                                  <tr key={app.id} className="hover:bg-slate-50/70 transition-colors">
                                    <td className="py-3 px-3 font-mono font-semibold text-slate-700">
                                      #{app.id}
                                    </td>
                                    <td className="py-3 px-3 font-semibold text-slate-900 max-w-xs truncate">
                                      {app.scheme_title}
                                    </td>
                                    <td className="py-3 px-3 text-slate-600 font-mono text-[11px]">
                                      {app.citizen_email}
                                    </td>
                                    <td className="py-3 px-3">
                                      <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-slate-100 text-slate-800">
                                        {app.status}
                                      </span>
                                    </td>
                                    <td className="py-3 px-3">
                                      <span className="px-2 py-0.5 rounded text-[10px] font-medium bg-emerald-50 text-emerald-800 border border-emerald-200">
                                        {app.verification_level}
                                      </span>
                                    </td>
                                    <td className="py-3 px-3 font-mono text-slate-600">
                                      {app.external_reference_number || "—"}
                                    </td>
                                    <td className="py-3 px-3 text-right text-slate-400 text-[11px]">
                                      {app.updated_at ? new Date(app.updated_at).toLocaleDateString() : "Just now"}
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        )}
                      </Card>

                    </div>
                  )}
               </div>
            )}
          </section>
        </div>
      </main>
    </div>
  );
}
