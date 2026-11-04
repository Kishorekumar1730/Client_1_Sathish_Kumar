import { useLocation, useNavigate } from "react-router-dom";
import { useState, useEffect, useMemo, useCallback } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Alert } from "../components/ui/Alert";
import { Input } from "../components/ui/Input";
import { 
  ArrowRight, 
  CheckCircle2, 
  ShieldCheck, 
  Loader2, 
  Search, 
  Filter, 
  RotateCcw, 
  ExternalLink,
  HelpCircle,
  AlertCircle,
  Sparkles,
  Info,
  ChevronDown,
  ChevronUp,
  XCircle,
  BookOpen
} from "lucide-react";
import { schemesService, type SchemeDTO, type RecommendationResponse } from "../services/schemesService";
import type { ApiError } from "../services/apiClient";

export function Recommendations() {
  const location = useLocation();
  const navigate = useNavigate();
  
  // Track active profile locally so it can be cleared or retried seamlessly
  const [currentProfile, setCurrentProfile] = useState<any>(location.state?.profile || null);
  const initialCategory = location.state?.category || "";
  const initialType = location.state?.type || "";

  const [schemes, setSchemes] = useState<SchemeDTO[]>([]);
  const [recommendationMeta, setRecommendationMeta] = useState<{
    ai_summary?: string;
    eligible_count?: number;
    potentially_eligible_count?: number;
    not_eligible_count?: number;
    total_matches?: number;
  }>({});
  const [isLoading, setIsLoading] = useState(true);
  const [isRetrying, setIsRetrying] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  // Search and filter states
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState<string>(initialCategory);
  const [selectedType, setSelectedType] = useState<string>(initialType);
  const [selectedTier, setSelectedTier] = useState<string>("ALL"); // "ALL" | "ELIGIBLE" | "POTENTIALLY_ELIGIBLE"
  
  // Track which cards have criteria details expanded
  const [expandedCards, setExpandedCards] = useState<Record<string, boolean>>({});

  const toggleCardExpanded = (id: string) => {
    setExpandedCards(prev => ({ ...prev, [id]: !prev[id] }));
  };

  // Sync state if navigation changes location.state
  useEffect(() => {
    if (location.state?.profile !== undefined) {
      setCurrentProfile(location.state.profile);
    }
  }, [location.state]);

  useEffect(() => {
    document.title = currentProfile 
      ? "Personalized Scheme Recommendations & Eligibility | GovSchemes" 
      : "Browse Verified Government Schemes & Loans | GovSchemes";
  }, [currentProfile]);

  // Initial and profile-change data fetcher with isMounted guard
  useEffect(() => {
    let isMounted = true;
    const controller = new AbortController();
    
    const fetchRecommendations = async () => {
      try {
        setIsLoading(true);
        setError(null);
        if (currentProfile) {
          const res: RecommendationResponse = await schemesService.getRecommendations(currentProfile, controller.signal);
          if (isMounted) {
            setSchemes(res.results || []);
            setRecommendationMeta({
              ai_summary: res.ai_summary,
              eligible_count: res.eligible_count,
              potentially_eligible_count: res.potentially_eligible_count,
              not_eligible_count: res.not_eligible_count,
              total_matches: res.total_matches
            });
          }
        } else {
          // If no profile, fetch real schemes from PostgreSQL database
          const res = await schemesService.getAllSchemes(undefined, controller.signal);
          if (isMounted) {
            setSchemes(res || []);
            setRecommendationMeta({});
          }
        }
      } catch (err: any) {
        if (!isMounted) return;
        if (err.name === "CanceledError" || err.code === "ERR_CANCELED" || err.message === "canceled") {
          return;
        }
        setError(err);
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    };

    fetchRecommendations();
    return () => {
      isMounted = false;
      controller.abort();
    };
  }, [currentProfile]);

  // Dedicated In-Place Retry Handler
  const handleRetry = useCallback(async () => {
    if (isLoading || isRetrying) return;
    try {
      setIsRetrying(true);
      setError(null);
      if (currentProfile) {
        const res = await schemesService.getRecommendations(currentProfile);
        setSchemes(res.results || []);
        setRecommendationMeta({
          ai_summary: res.ai_summary,
          eligible_count: res.eligible_count,
          potentially_eligible_count: res.potentially_eligible_count,
          not_eligible_count: res.not_eligible_count,
          total_matches: res.total_matches
        });
      } else {
        const res = await schemesService.getAllSchemes();
        setSchemes(res || []);
        setRecommendationMeta({});
      }
    } catch (err: any) {
      if (err.name !== "CanceledError" && err.code !== "ERR_CANCELED") {
        setError(err);
      }
    } finally {
      setIsRetrying(false);
      setIsLoading(false);
    }
  }, [isLoading, isRetrying, currentProfile]);

  // Dedicated Browse Public Directory Handler
  const handleBrowseDirectory = useCallback(async () => {
    setCurrentProfile(null);
    setError(null);
    setSelectedTier("ALL");
    navigate("/recommendations", { state: null, replace: true });
    try {
      setIsLoading(true);
      const res = await schemesService.getAllSchemes();
      setSchemes(res || []);
      setRecommendationMeta({});
    } catch (err: any) {
      if (err.name !== "CanceledError" && err.code !== "ERR_CANCELED") {
        setError(err);
      }
    } finally {
      setIsLoading(false);
    }
  }, [navigate]);

  // Derived filtered schemes
  const filteredSchemes = useMemo(() => {
    return schemes.filter((s) => {
      // 1. Classification Tier Filter
      if (selectedTier !== "ALL") {
        const code = s.classification_code || (s.score && s.score >= 80 ? "ELIGIBLE" : "POTENTIALLY_ELIGIBLE");
        if (code !== selectedTier) return false;
      }

      // 2. Search Query
      if (searchQuery.trim()) {
        const query = searchQuery.toLowerCase();
        const titleMatch = s.title?.toLowerCase().includes(query);
        const descMatch = s.description?.toLowerCase().includes(query);
        const deptMatch = s.department?.toLowerCase().includes(query);
        const catMatch = s.category?.toLowerCase().includes(query);
        if (!titleMatch && !descMatch && !deptMatch && !catMatch) return false;
      }

      // 3. Category Filter
      if (selectedCategory && selectedCategory !== "All") {
        const sCat = s.category?.toLowerCase();
        const filterCat = selectedCategory.toLowerCase();
        if (sCat !== filterCat && !sCat?.includes(filterCat)) return false;
      }

      // 4. Type Filter
      if (selectedType && selectedType !== "All") {
        const sType = (s as any).type?.toLowerCase() || "scheme";
        if (sType !== selectedType.toLowerCase()) return false;
      }

      return true;
    });
  }, [schemes, selectedTier, searchQuery, selectedCategory, selectedType]);

  const categoriesList = ["All", "Housing", "Students", "Business", "Dairy & Agri", "Personal"];

  return (
    <main className="gov-container py-10 max-w-5xl" role="main">
      {/* Header Section */}
      <header className="mb-8">
        <h1 className="text-3xl md:text-4xl font-heading font-bold text-slate-900 mb-3 tracking-tight">
          {currentProfile 
            ? "Your Verified Scheme Recommendations" 
            : selectedCategory && selectedCategory !== "All"
              ? `${selectedCategory} Schemes & Loans` 
              : "Government Schemes & Loans Directory"}
        </h1>

        {currentProfile ? (
          <div className="flex flex-col sm:flex-row sm:flex-wrap items-start sm:items-center gap-3 p-5 bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Active Profile:</span>
            <div className="flex flex-wrap gap-2 flex-1">
              {currentProfile.categories && currentProfile.categories.length > 0 ? (
                currentProfile.categories.map((cat: string) => (
                  <Badge key={cat} variant="info" className="font-semibold">{cat}</Badge>
                ))
              ) : (
                <Badge variant="outline" className="bg-white font-medium">{currentProfile.occupation || "Citizen"}</Badge>
              )}
              {currentProfile.age && (
                <Badge variant="outline" className="bg-white font-medium">{currentProfile.age} yrs</Badge>
              )}
              {currentProfile.annualIncome !== undefined && (
                <Badge variant="outline" className="bg-white font-medium">₹{Number(currentProfile.annualIncome).toLocaleString()} Income</Badge>
              )}
              {currentProfile.state && (
                <Badge variant="outline" className="bg-white font-medium">{currentProfile.state}</Badge>
              )}
              {currentProfile.socialCategory && (
                <Badge variant="outline" className="bg-white font-medium">{currentProfile.socialCategory}</Badge>
              )}
              {currentProfile.educationLevel && (
                <Badge variant="outline" className="bg-white font-medium">{currentProfile.educationLevel}</Badge>
              )}
              {currentProfile.residenceArea && (
                <Badge variant="outline" className="bg-white font-medium">{currentProfile.residenceArea}</Badge>
              )}
              {currentProfile.loanAmountRequested ? (
                <Badge variant="warning" className="font-medium">₹{Number(currentProfile.loanAmountRequested).toLocaleString()} Target Loan</Badge>
              ) : null}
            </div>
            <div className="flex items-center gap-2 mt-2 sm:mt-0 ml-auto">
              <Button variant="outline" size="sm" onClick={() => navigate("/eligibility")} className="bg-white hover:bg-slate-50">
                Adjust Answers
              </Button>
              <Button variant="ghost" size="sm" onClick={handleBrowseDirectory} className="text-slate-500 hover:text-slate-800">
                Clear Profile
              </Button>
            </div>
          </div>
        ) : (
          <div className="flex flex-col sm:flex-row sm:flex-wrap items-start sm:items-center gap-4 p-5 bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm">
            <p className="text-sm text-slate-600 flex-1 leading-relaxed">
              Currently browsing all verified government programs stored in our live PostgreSQL database. Check your eligibility for adaptive, multi-criteria matching and explainable rule evidence.
            </p>
            <Button variant="primary" onClick={() => navigate("/eligibility")} className="mt-2 sm:mt-0 shadow-sm">
              Check My Eligibility
            </Button>
          </div>
        )}
      </header>

      {/* AI & Deterministic Assessment Intelligence Card (when profile is active) */}
      {currentProfile && !isLoading && !error && (
        <section aria-label="Assessment Intelligence Overview" className="mb-8">
          <Card className="border border-slate-200 bg-white shadow-sm overflow-hidden">
            <CardContent className="p-6 md:p-7 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2.5 text-slate-900 font-bold text-base md:text-lg">
                  <div className="p-2 rounded bg-primary-700 text-white shadow-xs">
                    <Sparkles className="w-5 h-5" />
                  </div>
                  <span>Eligibility Assessment Intelligence</span>
                </div>
                
                {/* Metric Badges */}
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded text-xs font-bold bg-emerald-50 text-emerald-800 border border-emerald-200">
                    <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                    {recommendationMeta.eligible_count ?? schemes.filter(s => s.classification_code === "ELIGIBLE" || (s.score && s.score >= 80)).length} Confirmed Eligible
                  </span>
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded text-xs font-bold bg-amber-50 text-amber-800 border border-amber-200">
                    <HelpCircle className="w-3.5 h-3.5 text-amber-600" />
                    {recommendationMeta.potentially_eligible_count ?? schemes.filter(s => s.classification_code === "POTENTIALLY_ELIGIBLE" || (s.score && s.score < 80)).length} Potentially Eligible
                  </span>
                </div>
              </div>

              {/* Grounded Plain-Language Summary */}
              {recommendationMeta.ai_summary && (
                <div className="p-4 rounded-[var(--radius-card)] bg-slate-50 border border-slate-200 text-slate-700 text-sm leading-relaxed">
                  <p className="font-semibold text-slate-900 mb-1 flex items-center gap-1.5">
                    <BookOpen className="w-4 h-4 text-primary-600" /> Grounded Assessment Summary:
                  </p>
                  <p>{recommendationMeta.ai_summary}</p>
                </div>
              )}

              {/* Integrity & Non-Fabrication Guarantee */}
              <div className="flex items-start gap-2 text-xs text-slate-500 pt-1">
                <Info className="w-4 h-4 text-slate-400 shrink-0 mt-0.5" />
                <p>
                  <strong>Rule-Grounded Guarantee:</strong> All classifications are derived from verified official scheme conditions stored in PostgreSQL. AI assists plain-language synthesis, but never fabricates criteria or presents predictions as official government approval.
                </p>
              </div>
            </CardContent>
          </Card>
        </section>
      )}

      {/* Interactive Classification Tabs & Search Bar */}
      <section aria-label="Filters and search" className="bg-white p-5 rounded-[var(--radius-card)] border border-slate-200 shadow-sm mb-8 space-y-4">
        
        {/* Tier Classification Filter Tabs (Active when profile is provided) */}
        {currentProfile && (
          <div className="flex items-center gap-2 border-b border-slate-100 pb-3 overflow-x-auto">
            <span className="text-xs font-bold text-slate-500 uppercase tracking-wider shrink-0 mr-1">
              Match Status:
            </span>
            <button
              type="button"
              onClick={() => setSelectedTier("ALL")}
              className={`text-xs px-3.5 py-1.5 rounded-lg font-semibold transition-all flex items-center gap-1.5 ${
                selectedTier === "ALL"
                  ? "bg-slate-900 text-white shadow-xs"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              All Matches ({schemes.length})
            </button>
            <button
              type="button"
              onClick={() => setSelectedTier("ELIGIBLE")}
              className={`text-xs px-3.5 py-1.5 rounded-lg font-semibold transition-all flex items-center gap-1.5 ${
                selectedTier === "ELIGIBLE"
                  ? "bg-emerald-700 text-white shadow-xs"
                  : "bg-emerald-50 text-emerald-800 hover:bg-emerald-100 border border-emerald-200"
              }`}
            >
              <CheckCircle2 className="w-3.5 h-3.5" />
              Eligible Based on Rules ({recommendationMeta.eligible_count ?? schemes.filter(s => s.classification_code === "ELIGIBLE" || (s.score && s.score >= 80)).length})
            </button>
            <button
              type="button"
              onClick={() => setSelectedTier("POTENTIALLY_ELIGIBLE")}
              className={`text-xs px-3.5 py-1.5 rounded-lg font-semibold transition-all flex items-center gap-1.5 ${
                selectedTier === "POTENTIALLY_ELIGIBLE"
                  ? "bg-amber-700 text-white shadow-xs"
                  : "bg-amber-50 text-amber-800 hover:bg-amber-100 border border-amber-200"
              }`}
            >
              <HelpCircle className="w-3.5 h-3.5" />
              Potentially Eligible ({recommendationMeta.potentially_eligible_count ?? schemes.filter(s => s.classification_code === "POTENTIALLY_ELIGIBLE" || (s.score && s.score < 80)).length})
            </button>
          </div>
        )}

        {/* Search & Type Row */}
        <div className="flex flex-col md:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="w-5 h-5 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
            <Input
              type="text"
              placeholder="Search schemes by name, department, or keywords..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10 h-11 bg-slate-50/70 border-slate-200 focus:bg-white"
            />
          </div>
          
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider shrink-0 flex items-center gap-1">
              <Filter className="w-3.5 h-3.5" /> Type:
            </span>
            <div className="flex rounded-lg bg-slate-100 p-1 border border-slate-200 text-xs">
              {["All", "scheme", "loan"].map((t) => (
                <button
                  key={t}
                  type="button"
                  onClick={() => setSelectedType(t === "All" ? "" : t)}
                  className={`px-3 py-1.5 rounded-md font-medium transition-all ${
                    (t === "All" && !selectedType) || selectedType === t
                      ? "bg-white text-primary-900 shadow-xs font-semibold"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  {t === "All" ? "All" : t === "scheme" ? "Schemes / Subsidies" : "Loans / Guarantees"}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Category Pills */}
        <div className="flex items-center gap-2 overflow-x-auto pb-1 pt-1 scrollbar-none">
          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider shrink-0">Category:</span>
          {categoriesList.map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => setSelectedCategory(cat === "All" ? "" : cat)}
              className={`text-xs px-3 py-1.5 rounded-full font-medium transition-all whitespace-nowrap ${
                (cat === "All" && !selectedCategory) || selectedCategory === cat
                  ? "bg-primary-600 text-white shadow-xs font-semibold"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200/70"
              }`}
            >
              {cat}
            </button>
          ))}
          {(searchQuery || selectedCategory || selectedType || selectedTier !== "ALL") && (
            <button
              type="button"
              onClick={() => {
                setSearchQuery("");
                setSelectedCategory("");
                setSelectedType("");
                setSelectedTier("ALL");
              }}
              className="text-xs text-slate-500 hover:text-error-600 flex items-center gap-1 ml-auto shrink-0 pl-2 font-medium"
            >
              <RotateCcw className="w-3 h-3" /> Reset Filters
            </button>
          )}
        </div>
      </section>

      {/* Main Results Listing */}
      <div className="space-y-6">
        {isLoading && (
          <div className="flex flex-col items-center justify-center py-20 text-slate-500">
            <Loader2 className="w-10 h-10 animate-spin mb-4 text-primary-600" />
            <p className="text-lg font-medium">Querying verified database records & evaluating eligibility rules...</p>
          </div>
        )}

        {error && !isLoading && (
          <div className="flex flex-col gap-5 p-6 bg-white rounded-[var(--radius-card)] border border-error-200 shadow-sm">
            <Alert 
              type="error" 
              title="Unable to load recommendations" 
              message={error.message || "An unexpected error occurred while communicating with the server."} 
            />
            <div className="flex flex-wrap gap-3">
              <Button 
                variant="primary" 
                onClick={handleRetry}
                disabled={isRetrying || isLoading}
                className="flex items-center gap-2"
              >
                {isRetrying ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span>Retrying Request...</span>
                  </>
                ) : (
                  <span>Retry Request</span>
                )}
              </Button>
              <Button 
                variant="outline" 
                onClick={handleBrowseDirectory}
                disabled={isRetrying || isLoading}
              >
                Browse Public Directory
              </Button>
            </div>
          </div>
        )}

        {/* Empty state: No records matching profile */}
        {!isLoading && !error && schemes.length === 0 && (
          <div className="flex flex-col items-center justify-center p-12 bg-white rounded-[var(--radius-card)] border border-slate-200 text-center shadow-sm">
            <div className="w-14 h-14 rounded bg-amber-50 flex items-center justify-center text-amber-600 mb-4 border border-amber-200">
              <Search className="w-7 h-7" />
            </div>
            <h3 className="text-xl font-bold text-slate-900 mb-2">No matching schemes or loans found</h3>
            <p className="text-slate-600 max-w-md mb-6 leading-relaxed text-sm">
              No matching schemes or loans were found for your current profile details. You can update your answers or explore all available programs in our public directory.
            </p>
            <div className="flex flex-wrap gap-3 justify-center">
              <Button variant="primary" onClick={() => navigate("/eligibility")}>
                Adjust Profile Answers
              </Button>
              <Button variant="outline" onClick={handleBrowseDirectory}>
                Browse Public Directory
              </Button>
            </div>
          </div>
        )}

        {/* Empty state: Schemes exist but current search/category filter has no matches */}
        {!isLoading && !error && schemes.length > 0 && filteredSchemes.length === 0 && (
          <div className="flex flex-col items-center justify-center p-12 bg-white rounded-[var(--radius-card)] border border-slate-200 text-center shadow-sm">
            <div className="w-14 h-14 rounded bg-slate-100 flex items-center justify-center text-slate-500 mb-4">
              <Search className="w-7 h-7" />
            </div>
            <h3 className="text-xl font-bold text-slate-900 mb-2">No programs match current filters</h3>
            <p className="text-slate-500 max-w-md mb-6 leading-relaxed text-sm">
              We couldn't find any programs matching your keyword, tier, or category filters. Try clearing your filters to view all available matches.
            </p>
            <Button 
              variant="outline" 
              onClick={() => {
                setSearchQuery("");
                setSelectedCategory("");
                setSelectedType("");
                setSelectedTier("ALL");
              }}
            >
              Clear All Filters
            </Button>
          </div>
        )}

        {!isLoading && !error && filteredSchemes.length > 0 && (
          <div className="flex items-center justify-between pb-2 text-sm text-slate-500">
            <span className="font-medium">
              Showing <strong>{filteredSchemes.length}</strong> {filteredSchemes.length === 1 ? "program" : "programs"}
              {selectedTier !== "ALL" ? ` (${selectedTier === "ELIGIBLE" ? "Eligible" : "Potentially Eligible"})` : ""}
              {selectedCategory ? ` in ${selectedCategory}` : ""}
            </span>
          </div>
        )}

        {/* Individual Scheme Recommendation Cards */}
        {!isLoading && !error && filteredSchemes.map((scheme) => {
          const isExpanded = !!expandedCards[scheme.id];
          const classification = scheme.classification_code || (scheme.score && scheme.score >= 80 ? "ELIGIBLE" : "POTENTIALLY_ELIGIBLE");
          
          return (
            <Card 
              key={scheme.id} 
              className={`overflow-hidden border transition-all duration-300 relative group bg-white shadow-sm hover:shadow-md ${
                classification === "ELIGIBLE"
                  ? "border-emerald-200/90 hover:border-emerald-300"
                  : "border-slate-200/90 hover:border-amber-300"
              }`}
            >
              <div className="flex flex-col md:flex-row">
                <div className="flex-1 p-6 md:p-8">
                  <CardHeader className="p-0 pb-4">
                    
                    {/* Top Badges Row */}
                    <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
                      <div className="flex items-center gap-2 flex-wrap">
                        
                        {/* Three-Tier Classification Badge */}
                        {classification === "ELIGIBLE" ? (
                          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800 border border-emerald-300">
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                            Eligible Based on Available Rules
                          </span>
                        ) : classification === "POTENTIALLY_ELIGIBLE" ? (
                          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-amber-100 text-amber-800 border border-amber-300">
                            <HelpCircle className="w-3.5 h-3.5 text-amber-600" />
                            Potentially Eligible — More Info Needed
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-slate-100 text-slate-700 border border-slate-300">
                            <XCircle className="w-3.5 h-3.5 text-slate-500" />
                            Not Eligible Based on Known Criteria
                          </span>
                        )}

                        <Badge variant="info" className="px-2.5 py-0.5 text-xs font-semibold">{scheme.category}</Badge>
                        
                        {(scheme as any).type === "loan" ? (
                          <Badge variant="warning" className="px-2.5 py-0.5 text-xs font-semibold uppercase">Loan / Credit</Badge>
                        ) : (
                          <Badge variant="default" className="px-2.5 py-0.5 text-xs font-semibold uppercase">Subsidy / Scheme</Badge>
                        )}
                        
                        {scheme.link_status === "verified" ? (
                          <Badge variant="success" className="px-2 py-0.5 text-xs font-semibold">Verified Portal</Badge>
                        ) : scheme.link_status === "info_only" ? (
                          <Badge variant="info" className="px-2 py-0.5 text-xs font-semibold">Guidelines Verified</Badge>
                        ) : null}
                      </div>

                      {/* Deterministic Relevance Score */}
                      {scheme.score && (
                        <div className="flex items-center gap-1.5 text-emerald-800 bg-emerald-50 px-3 py-1 rounded-full text-xs font-bold border border-emerald-200">
                          <ShieldCheck className="w-4 h-4 text-emerald-600" />
                          {scheme.score}/100 Match
                        </div>
                      )}
                    </div>

                    {/* Scheme Title & Department */}
                    <div className="space-y-1">
                      <CardTitle className="text-xl md:text-2xl font-heading font-bold text-slate-900 group-hover:text-primary-700 transition-colors">
                        {scheme.title}
                      </CardTitle>
                      <p className="text-xs text-slate-500 font-medium">
                        {scheme.department} {scheme.jurisdiction ? `• ${scheme.jurisdiction}` : ""}
                      </p>
                    </div>
                  </CardHeader>

                  <CardContent className="p-0 space-y-4">
                    <p className="text-slate-600 text-sm md:text-base leading-relaxed">
                      {scheme.description}
                    </p>

                    {/* Key Benefit Highlights Box */}
                    <div className="bg-primary-50/60 p-4 rounded-xl border border-primary-100">
                      <span className="text-xs font-bold text-primary-800 block uppercase tracking-wider mb-1">
                        Official Benefit
                      </span>
                      <p className="text-xs md:text-sm text-primary-950 font-medium leading-snug">
                        {scheme.key_benefit || (scheme.benefits && scheme.benefits[0]) || "See official guidelines for assistance amount."}
                      </p>
                    </div>

                    {/* Plain-Language AI Explanation Box (when generated) */}
                    {scheme.ai_explanation && (
                      <div className="bg-indigo-50/50 p-4 rounded-xl border border-indigo-100/80 space-y-1.5">
                        <span className="text-xs font-bold text-indigo-900 flex items-center gap-1.5 uppercase tracking-wider">
                          <Sparkles className="w-3.5 h-3.5 text-indigo-600" /> Plain-Language Assessment:
                        </span>
                        <p className="text-xs md:text-sm text-slate-700 leading-relaxed">
                          {scheme.ai_explanation}
                        </p>
                      </div>
                    )}

                    {/* Criteria Breakdown Accordion Toggle */}
                    <div className="pt-1">
                      <button
                        type="button"
                        onClick={() => toggleCardExpanded(scheme.id)}
                        className="text-xs font-bold text-primary-600 hover:text-primary-800 flex items-center gap-1.5 transition-colors focus:outline-none focus:ring-2 focus:ring-primary-500 rounded p-1"
                        aria-expanded={isExpanded}
                      >
                        <span>{isExpanded ? "Hide Criteria Evidence & Questions" : "View Criteria Breakdown & Verification Evidence"}</span>
                        {isExpanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
                      </button>

                      {/* Expandable Evidence & Criteria Panel */}
                      {isExpanded && (
                        <div className="mt-3 p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-3.5 text-xs text-slate-700 animate-fadeIn">
                          
                          {/* Criteria Satisfied */}
                          {scheme.criteria_satisfied && scheme.criteria_satisfied.length > 0 && (
                            <div>
                              <span className="font-bold text-emerald-800 uppercase tracking-wider block mb-1.5 flex items-center gap-1">
                                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" /> Criteria Satisfied:
                              </span>
                              <ul className="space-y-1 pl-4 list-disc text-slate-700">
                                {scheme.criteria_satisfied.map((item, idx) => (
                                  <li key={idx}>{item}</li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {/* Missing Information / Conditional Questions */}
                          {scheme.missing_information && scheme.missing_information.length > 0 && (
                            <div className="pt-2 border-t border-slate-200/70">
                              <span className="font-bold text-amber-800 uppercase tracking-wider block mb-1.5 flex items-center gap-1">
                                <HelpCircle className="w-3.5 h-3.5 text-amber-600" /> Required Information / Questions to Answer:
                              </span>
                              <ul className="space-y-1 pl-4 list-disc text-slate-700">
                                {scheme.missing_information.map((item, idx) => (
                                  <li key={idx}>{item}</li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {/* Unmet Criteria (if any) */}
                          {scheme.criteria_unmet && scheme.criteria_unmet.length > 0 && (
                            <div className="pt-2 border-t border-slate-200/70">
                              <span className="font-bold text-error-800 uppercase tracking-wider block mb-1.5 flex items-center gap-1">
                                <AlertCircle className="w-3.5 h-3.5 text-error-600" /> Known Criteria Conflicts:
                              </span>
                              <ul className="space-y-1 pl-4 list-disc text-slate-700">
                                {scheme.criteria_unmet.map((item, idx) => (
                                  <li key={idx}>{item}</li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {/* Important Restrictions */}
                          {scheme.important_restrictions && scheme.important_restrictions.length > 0 && (
                            <div className="pt-2 border-t border-slate-200/70">
                              <span className="font-bold text-slate-800 uppercase tracking-wider block mb-1">
                                Important Restrictions:
                              </span>
                              <ul className="space-y-1 pl-4 list-disc text-slate-600">
                                {scheme.important_restrictions.map((item, idx) => (
                                  <li key={idx}>{item}</li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {/* Source Verification Provenance */}
                          <div className="pt-2 border-t border-slate-200/70 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
                            <span>
                              <strong>Source:</strong> {scheme.source_name || "Official Government Gazette / Portal"}
                            </span>
                            <span>
                              <strong>Verified:</strong> {scheme.last_verified_at ? new Date(scheme.last_verified_at).toLocaleDateString() : "Active"}
                            </span>
                          </div>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </div>

                {/* Right Action Column */}
                <div className="bg-slate-50/70 md:w-64 p-6 flex flex-col justify-center border-t md:border-t-0 md:border-l border-slate-100 gap-3">
                  {scheme.is_direct_apply && (scheme.official_application_url || scheme.official_url) ? (
                    <Button
                      className="w-full text-sm font-semibold shadow-xs flex items-center justify-center gap-1.5 bg-primary-600 hover:bg-primary-700"
                      onClick={() => window.open(scheme.official_application_url || scheme.official_url, "_blank", "noopener,noreferrer")}
                      aria-label={`Apply on official portal for ${scheme.title}`}
                    >
                      Apply on Official Portal <ExternalLink className="w-3.5 h-3.5" />
                    </Button>
                  ) : (
                    <div className="space-y-1.5 text-center">
                      <p className="text-[11px] text-slate-500 leading-tight">
                        {scheme.link_status === "info_only"
                          ? "Application is processed offline via District Office / CSC."
                          : "Official portal link under scheduled verification."}
                      </p>
                      <Button
                        variant="primary"
                        className="w-full text-sm font-semibold shadow-xs"
                        onClick={() => navigate(`/enquiry/${scheme.id}`)}
                      >
                        Submit On-Site Enquiry
                      </Button>
                    </div>
                  )}

                  <Button
                    variant="outline"
                    className="w-full text-sm bg-white hover:bg-slate-50"
                    onClick={() => navigate((scheme as any).type === "loan" ? `/loan/${scheme.id}` : `/scheme/${scheme.id}`)}
                  >
                    {(scheme as any).type === "loan" ? "View Loan Details" : "View Scheme Details"} <ArrowRight className="w-3.5 h-3.5 ml-1.5" />
                  </Button>

                  <p className="text-[10px] text-slate-500 text-center leading-tight">
                    Decision subject to issuing department's final verification.
                  </p>
                </div>
              </div>
            </Card>
          );
        })}
      </div>
    </main>
  );
}
