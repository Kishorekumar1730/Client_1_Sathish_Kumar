import { useState, useEffect, useMemo, useCallback } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { Card } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Alert } from "../components/ui/Alert";
import { Input } from "../components/ui/Input";
import { 
  Search, 
  Filter, 
  RotateCcw, 
  ExternalLink, 
  ArrowRight, 
  CheckCircle2, 
  ShieldCheck, 
  Loader2, 
  GraduationCap, 
  Tractor, 
  Home as HomeIcon, 
  HeartHandshake, 
  ChevronLeft, 
  ChevronRight,
  Sparkles,
  Info
} from "lucide-react";
import { schemesService, type SchemeDTO } from "../services/schemesService";
import type { ApiError } from "../services/apiClient";

const SCHEME_CATEGORIES = [
  { id: "All", label: "All Schemes" },
  { id: "Students", label: "Scholarships & Education", icon: GraduationCap },
  { id: "Dairy & Agri", label: "Agriculture & Farming", icon: Tractor },
  { id: "Housing", label: "Housing Assistance", icon: HomeIcon },
  { id: "Personal", label: "Social Welfare & Seniors", icon: HeartHandshake },
  { id: "Business", label: "Business Subsidies", icon: Sparkles },
];

const BENEFICIARY_GROUPS = [
  "All Beneficiaries",
  "Students",
  "Farmers & Dairy",
  "Women",
  "Senior Citizens",
  "Persons with Disabilities",
  "General Citizens"
];

const STATES_LIST = [
  "All India / Central",
  "Tamil Nadu",
  "Andhra Pradesh",
  "Karnataka",
  "Kerala",
  "Maharashtra",
  "Uttar Pradesh",
  "Delhi"
];

export function BrowseSchemes() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();

  const initialSearch = searchParams.get("search") || "";
  const initialCategory = searchParams.get("category") || "All";

  const [schemes, setSchemes] = useState<SchemeDTO[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRetrying, setIsRetrying] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  // Filters state
  const [searchQuery, setSearchQuery] = useState(initialSearch);
  const [selectedCategory, setSelectedCategory] = useState(initialCategory);
  const [selectedBeneficiary, setSelectedBeneficiary] = useState("All Beneficiaries");
  const [selectedState, setSelectedState] = useState("All India / Central");

  // Pagination state
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 9;

  useEffect(() => {
    document.title = "Browse Government Schemes | GovSchemes";
  }, []);

  // Synchronize when URL searchParams change
  useEffect(() => {
    const q = searchParams.get("search");
    if (q !== null && q !== searchQuery) {
      setSearchQuery(q);
      setCurrentPage(1);
    }
    const cat = searchParams.get("category");
    if (cat && cat !== selectedCategory) {
      setSelectedCategory(cat);
      setCurrentPage(1);
    }
  }, [searchParams]);

  const fetchSchemes = useCallback(async (signal?: AbortSignal) => {
    try {
      setIsLoading(true);
      setError(null);
      // Specifically fetch records where type='scheme' (excludes loan-only products)
      const data = await schemesService.getAllSchemes({ type: "scheme" }, signal);
      setSchemes(data || []);
    } catch (err: any) {
      if (err.name === "CanceledError" || err.code === "ERR_CANCELED" || err.message === "canceled") {
        return;
      }
      setError(err);
    } finally {
      setIsLoading(false);
      setIsRetrying(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    fetchSchemes(controller.signal);
    return () => {
      controller.abort();
    };
  }, [fetchSchemes]);

  const handleRetry = () => {
    setIsRetrying(true);
    fetchSchemes();
  };

  const resetFilters = () => {
    setSearchQuery("");
    setSelectedCategory("All");
    setSelectedBeneficiary("All Beneficiaries");
    setSelectedState("All India / Central");
    setCurrentPage(1);
    setSearchParams({});
  };

  // Client-side filtering across verified scheme fields
  const filteredSchemes = useMemo(() => {
    return schemes.filter((scheme) => {
      // 1. Text Search (title, department, description, key_benefit)
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const matchesTitle = scheme.title?.toLowerCase().includes(q);
        const matchesDept = scheme.department?.toLowerCase().includes(q);
        const matchesDesc = scheme.description?.toLowerCase().includes(q);
        const matchesBenefit = scheme.key_benefit?.toLowerCase().includes(q);
        if (!matchesTitle && !matchesDept && !matchesDesc && !matchesBenefit) {
          return false;
        }
      }

      // 2. Category Filter
      if (selectedCategory !== "All") {
        const cat = scheme.category?.toLowerCase() || "";
        const target = selectedCategory.toLowerCase();
        if (!cat.includes(target) && target !== cat) {
          return false;
        }
      }

      // 3. Beneficiary Filter
      if (selectedBeneficiary !== "All Beneficiaries") {
        const b = selectedBeneficiary.toLowerCase();
        const fullText = `${scheme.title} ${scheme.description} ${scheme.category} ${JSON.stringify(scheme.eligibility_rules || {})}`.toLowerCase();
        if (b.includes("student") && !fullText.includes("student") && !fullText.includes("education") && !fullText.includes("scholarship")) {
          return false;
        }
        if (b.includes("farmer") && !fullText.includes("farmer") && !fullText.includes("kisan") && !fullText.includes("agri")) {
          return false;
        }
        if (b.includes("women") && !fullText.includes("women") && !fullText.includes("female") && !fullText.includes("girl") && !fullText.includes("mahila")) {
          return false;
        }
        if (b.includes("senior") && !fullText.includes("senior") && !fullText.includes("old age") && !fullText.includes("pension") && !fullText.includes("elder")) {
          return false;
        }
        if (b.includes("disabilit") && !fullText.includes("disabilit") && !fullText.includes("differently abled") && !fullText.includes("handicapped")) {
          return false;
        }
      }

      // 4. State / Jurisdiction Filter
      if (selectedState !== "All India / Central") {
        const sApplicability = scheme.state_applicability?.toLowerCase() || "all";
        const isCentral = sApplicability === "all" || sApplicability === "central" || sApplicability === "all india";
        const matchesState = sApplicability.includes(selectedState.toLowerCase());
        if (!isCentral && !matchesState) {
          return false;
        }
      }

      return true;
    });
  }, [schemes, searchQuery, selectedCategory, selectedBeneficiary, selectedState]);

  // Pagination calculation
  const totalPages = Math.ceil(filteredSchemes.length / itemsPerPage);
  const paginatedSchemes = useMemo(() => {
    const start = (currentPage - 1) * itemsPerPage;
    return filteredSchemes.slice(start, start + itemsPerPage);
  }, [filteredSchemes, currentPage]);

  const hasActiveFilters = searchQuery !== "" || selectedCategory !== "All" || selectedBeneficiary !== "All Beneficiaries" || selectedState !== "All India / Central";

  return (
    <main className="container mx-auto px-4 py-12 max-w-7xl" role="main">
      {/* Header & Page Purpose */}
      <header className="mb-10 text-center max-w-3xl mx-auto">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary-100 text-primary-800 text-xs font-bold mb-3 shadow-xs">
          <Sparkles className="w-3.5 h-3.5 text-primary-600" />
          Public Welfare & Assistance Directory
        </div>
        <h1 className="text-3xl md:text-5xl font-heading font-bold text-slate-900 tracking-tight mb-4">
          Browse Government Schemes
        </h1>
        <p className="text-base md:text-lg text-slate-600 leading-relaxed">
          Discover verified central and state assistance programs, educational scholarships, agricultural subsidies, housing grants, and citizen social welfare initiatives.
        </p>

        {/* Live Database Provenance Badge */}
        <div className="flex items-center justify-center gap-4 mt-6 text-xs text-slate-500">
          <span className="flex items-center gap-1.5 font-medium">
            <CheckCircle2 className="w-4 h-4 text-success-600" />
            {schemes.length} Verified Assistance Schemes
          </span>
          <span className="w-1 h-1 rounded-full bg-slate-300"></span>
          <span className="flex items-center gap-1.5 font-medium">
            <ShieldCheck className="w-4 h-4 text-primary-600" />
            Official Gazette Grounded
          </span>
        </div>
      </header>

      {/* Interactive Search & Filter Controls */}
      <section aria-label="Scheme filters" className="bg-white p-5 rounded-lg border border-slate-200 shadow-2xs mb-8 space-y-4">
        {/* Search Bar & State Dropdown */}
        <div className="flex flex-col md:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
            <Input
              type="text"
              placeholder="Search schemes by name, department, or keywords (e.g., scholarship, farmer, housing)..."
              value={searchQuery}
              onChange={(e) => {
                setSearchQuery(e.target.value);
                setCurrentPage(1);
              }}
              className="pl-9 h-10 bg-white border-slate-300 focus:border-primary-600 text-sm"
              aria-label="Search schemes by keyword"
            />
          </div>

          <div className="flex items-center gap-2">
            <div className="w-full md:w-52">
              <select
                value={selectedState}
                onChange={(e) => {
                  setSelectedState(e.target.value);
                  setCurrentPage(1);
                }}
                className="w-full h-10 rounded-md border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-700 focus:outline-none focus:ring-2 focus:ring-primary-600 focus:border-primary-600"
                aria-label="Filter by state or jurisdiction"
              >
                {STATES_LIST.map((state) => (
                  <option key={state} value={state}>
                    {state}
                  </option>
                ))}
              </select>
            </div>

            {hasActiveFilters && (
              <Button
                variant="outline"
                size="sm"
                onClick={resetFilters}
                className="h-10 px-3 text-xs text-slate-600 hover:text-error-700 shrink-0 flex items-center gap-1.5 border-slate-300"
                title="Reset all filters"
              >
                <RotateCcw className="w-3.5 h-3.5" /> Reset
              </Button>
            )}
          </div>
        </div>

        {/* Category Filter Pills */}
        <div className="space-y-1.5 pt-2 border-t border-slate-100">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1">
              <Filter className="w-3 h-3 text-slate-400" /> Category:
            </span>
          </div>
          <div className="flex items-center gap-1.5 overflow-x-auto pb-1 scrollbar-none">
            {SCHEME_CATEGORIES.map((cat) => (
              <button
                key={cat.id}
                type="button"
                onClick={() => {
                  setSelectedCategory(cat.id);
                  setCurrentPage(1);
                }}
                className={`text-xs px-3 py-1.5 rounded-md font-medium transition-colors whitespace-nowrap flex items-center gap-1.5 border ${
                  selectedCategory === cat.id
                    ? "bg-primary-600 text-white border-primary-600 font-semibold shadow-2xs"
                    : "bg-white text-slate-700 border-slate-200 hover:bg-slate-50 hover:border-slate-300"
                }`}
              >
                {cat.icon && <cat.icon className="w-3.5 h-3.5" />}
                {cat.label}
              </button>
            ))}
          </div>
        </div>

        {/* Beneficiary Filter Pills */}
        <div className="space-y-1.5 pt-2 border-t border-slate-100">
          <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
            Target Beneficiaries:
          </span>
          <div className="flex items-center gap-1.5 overflow-x-auto pb-1 scrollbar-none">
            {BENEFICIARY_GROUPS.map((group) => (
              <button
                key={group}
                type="button"
                onClick={() => {
                  setSelectedBeneficiary(group);
                  setCurrentPage(1);
                }}
                className={`text-xs px-2.5 py-1 rounded-md font-medium transition-colors whitespace-nowrap border ${
                  selectedBeneficiary === group
                    ? "bg-navy-900 text-white border-navy-900 font-semibold"
                    : "bg-white text-slate-600 border-slate-200 hover:bg-slate-50"
                }`}
              >
                {group}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Main Results Listing */}
      <div className="space-y-6">
        {isLoading && (
          <div className="flex flex-col items-center justify-center py-20 text-slate-500">
            <Loader2 className="w-8 h-8 animate-spin mb-3 text-primary-600" />
            <p className="text-sm font-medium">Loading verified government schemes...</p>
          </div>
        )}

        {error && !isLoading && (
          <div className="flex flex-col gap-4 p-6 bg-white rounded-lg border border-error-200 shadow-2xs">
            <Alert
              type="error"
              title="Unable to load government schemes"
              message={error.message || "An unexpected error occurred while communicating with the database."}
            />
            <div>
              <Button variant="primary" size="sm" onClick={handleRetry} disabled={isRetrying} className="flex items-center gap-2">
                {isRetrying ? <Loader2 className="w-4 h-4 animate-spin" /> : <RotateCcw className="w-4 h-4" />}
                Retry Request
              </Button>
            </div>
          </div>
        )}

        {/* Empty State */}
        {!isLoading && !error && filteredSchemes.length === 0 && (
          <div className="flex flex-col items-center justify-center p-12 bg-white rounded-lg border border-slate-200 text-center shadow-2xs">
            <div className="w-12 h-12 rounded-md bg-slate-100 flex items-center justify-center text-slate-400 mb-3">
              <Search className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-slate-900 mb-1">No matching government schemes found</h3>
            <p className="text-slate-500 max-w-md mb-5 leading-relaxed text-xs">
              We couldn't find any assistance schemes matching your filters. Try resetting filters to view all verified programs.
            </p>
            <Button variant="outline" size="sm" onClick={resetFilters}>
              Reset All Filters
            </Button>
          </div>
        )}

        {/* Results Count Summary */}
        {!isLoading && !error && filteredSchemes.length > 0 && (
          <div className="flex items-center justify-between pb-1 text-xs text-slate-600">
            <span className="font-medium">
              Showing <strong>{(currentPage - 1) * itemsPerPage + 1}–{Math.min(currentPage * itemsPerPage, filteredSchemes.length)}</strong> of <strong>{filteredSchemes.length}</strong> government schemes
              {selectedCategory !== "All" ? ` in ${selectedCategory}` : ""}
            </span>
            <span className="text-[11px] bg-slate-100 text-slate-700 px-2 py-0.5 rounded border border-slate-200 font-semibold">
              Assistance & Subsidies Only
            </span>
          </div>
        )}

        {/* Scheme Cards Grid */}
        {!isLoading && !error && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {paginatedSchemes.map((scheme) => (
              <Card
                key={scheme.id}
                className="overflow-hidden border border-slate-200 hover:border-slate-300 transition-colors flex flex-col bg-white rounded-lg shadow-2xs group"
              >
                <div className="p-5 flex-1 flex flex-col">
                  {/* Top Badges */}
                  <div className="flex items-center justify-between gap-2 mb-2.5">
                    <Badge variant="default" className="text-[11px] font-semibold bg-slate-100 text-slate-700 border-slate-200">
                      {scheme.category}
                    </Badge>
                    {scheme.link_status === "verified" ? (
                      <span className="inline-flex items-center gap-1 text-[11px] font-bold text-success-700 bg-success-50 px-2 py-0.5 rounded border border-success-200">
                        <CheckCircle2 className="w-3 h-3 text-success-600" /> Portal Verified
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 text-[11px] font-medium text-slate-600 bg-slate-50 px-2 py-0.5 rounded border border-slate-200">
                        <Info className="w-3 h-3 text-slate-400" /> Guidelines Verified
                      </span>
                    )}
                  </div>

                  {/* Title & Department */}
                  <h3 className="text-base font-bold text-slate-900 group-hover:text-primary-700 transition-colors line-clamp-2 mb-1 leading-snug">
                    <Link to={`/schemes/${scheme.id}`} className="hover:underline">
                      {scheme.title}
                    </Link>
                  </h3>
                  <p className="text-xs text-slate-500 font-medium mb-3 line-clamp-1">
                    {scheme.department} {scheme.jurisdiction ? `• ${scheme.jurisdiction}` : ""}
                  </p>

                  {/* Description */}
                  <p className="text-xs text-slate-600 leading-relaxed line-clamp-3 mb-4">
                    {scheme.description}
                  </p>

                  {/* Key Benefit Highlight */}
                  <div className="mt-auto bg-primary-50/70 p-3 rounded-md border border-primary-100 text-xs mb-4">
                    <span className="font-bold text-primary-900 block uppercase tracking-wider text-[10px] mb-0.5">
                      Government Benefit:
                    </span>
                    <p className="text-primary-950 font-medium line-clamp-2 leading-relaxed">
                      {scheme.key_benefit || (scheme.benefits && scheme.benefits[0]) || "Financial grant and welfare support."}
                    </p>
                  </div>

                  {/* Actions */}
                  <div className="pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      className="text-xs flex-1 justify-center bg-white hover:bg-slate-50 border-slate-300"
                      onClick={() => navigate(`/schemes/${scheme.id}`)}
                    >
                      View Details <ArrowRight className="w-3.5 h-3.5 ml-1" />
                    </Button>

                    {scheme.is_direct_apply && (scheme.official_application_url || scheme.official_url) ? (
                      <Button
                        size="sm"
                        className="text-xs flex-1 justify-center shadow-2xs bg-primary-600 hover:bg-primary-700 text-white"
                        onClick={() => window.open(scheme.official_application_url || scheme.official_url, "_blank", "noopener,noreferrer")}
                        aria-label={`Apply on official portal for ${scheme.title}`}
                      >
                        Official Apply <ExternalLink className="w-3 h-3 ml-1" />
                      </Button>
                    ) : (
                      <Button
                        variant="secondary"
                        size="sm"
                        className="text-xs flex-1 justify-center"
                        onClick={() => navigate(`/enquiry/${scheme.id}`)}
                      >
                        Guidance Info
                      </Button>
                    )}
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}

        {/* Pagination Controls */}
        {!isLoading && !error && totalPages > 1 && (
          <nav aria-label="Schemes pagination" className="flex items-center justify-center gap-2 pt-6">
            <Button
              variant="outline"
              size="sm"
              onClick={() => {
                setCurrentPage((p) => Math.max(p - 1, 1));
                window.scrollTo({ top: 300, behavior: "smooth" });
              }}
              disabled={currentPage === 1}
              className="flex items-center gap-1 text-xs"
            >
              <ChevronLeft className="w-4 h-4" /> Previous
            </Button>

            <span className="text-xs font-semibold text-slate-700 px-3">
              Page {currentPage} of {totalPages}
            </span>

            <Button
              variant="outline"
              size="sm"
              onClick={() => {
                setCurrentPage((p) => Math.min(p + 1, totalPages));
                window.scrollTo({ top: 300, behavior: "smooth" });
              }}
              disabled={currentPage === totalPages}
              className="flex items-center gap-1 text-xs"
            >
              Next <ChevronRight className="w-4 h-4" />
            </Button>
          </nav>
        )}
      </div>
    </main>
  );
}
