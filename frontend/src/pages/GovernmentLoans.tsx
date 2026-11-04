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
  Coins, 
  Loader2, 
  Briefcase, 
  GraduationCap, 
  Tractor, 
  Home as HomeIcon, 
  Building2, 
  ShieldCheck, 
  ChevronLeft, 
  ChevronRight,
  Info,
  Banknote
} from "lucide-react";
import { schemesService, type SchemeDTO } from "../services/schemesService";
import type { ApiError } from "../services/apiClient";

const LOAN_CATEGORIES = [
  { id: "All", label: "All Loans" },
  { id: "Business", label: "Business & MSME Loans", icon: Briefcase },
  { id: "Dairy & Agri", label: "Agriculture & Livestock Loans", icon: Tractor },
  { id: "Students", label: "Education Loans", icon: GraduationCap },
  { id: "Housing", label: "Housing Loans & Subsidies", icon: HomeIcon },
  { id: "Personal", label: "Artisan & Micro Credit", icon: Banknote },
];

const LOAN_AMOUNT_RANGES = [
  { id: "all", label: "All Amounts" },
  { id: "micro", label: "Micro Credit (Up to ₹50,000)", min: 0, max: 50000 },
  { id: "small", label: "Small Loans (₹50,000 to ₹10L)", min: 50000, max: 1000000 },
  { id: "medium", label: "Medium Loans (₹10L to ₹1 Crore)", min: 1000000, max: 10000000 },
  { id: "large", label: "Large / Enterprise (> ₹1 Crore)", min: 10000000, max: Infinity },
];

const BENEFICIARY_GROUPS = [
  "All Beneficiaries",
  "Entrepreneurs & MSMEs",
  "Farmers & Dairy Producers",
  "Students",
  "Women Entrepreneurs",
  "Traditional Artisans",
  "Persons with Disabilities"
];

// Helper to format loan amounts into clear Indian denominations (Lakhs / Crores)
function formatLoanAmount(amount?: number | null): string {
  if (!amount || amount <= 0) return "Not specified in verified sources";
  if (amount >= 10000000) {
    const cr = amount / 10000000;
    return `Up to ₹${cr % 1 === 0 ? cr.toFixed(0) : cr.toFixed(2)} Crore`;
  }
  if (amount >= 100000) {
    const lakh = amount / 100000;
    return `Up to ₹${lakh % 1 === 0 ? lakh.toFixed(0) : lakh.toFixed(1)} Lakhs`;
  }
  return `Up to ₹${amount.toLocaleString()}`;
}

// Helper to extract or describe credit mechanism
function getCreditMechanism(loan: SchemeDTO): { label: string; description: string } {
  const title = loan.title.toLowerCase();
  const desc = loan.description.toLowerCase();
  
  if (title.includes("guarantee") || desc.includes("guarantee") || title.includes("cgtmse")) {
    return {
      label: "Collateral-Free Credit Guarantee",
      description: "Government guarantees loan repayment to commercial banks without collateral."
    };
  }
  if (title.includes("subsidy") || desc.includes("subvention") || desc.includes("subsidy") || title.includes("clss") || title.includes("pmegp")) {
    return {
      label: "Capital / Interest Subsidized Credit",
      description: "Government reimburses upfront capital subsidy or ongoing interest subvention."
    };
  }
  if (title.includes("kisan") || title.includes("kcc")) {
    return {
      label: "Subsidized Working Capital (KCC)",
      description: "Concessional agricultural credit at 4%–7% p.a. with prompt repayment incentives."
    };
  }
  if (title.includes("differently abled") || title.includes("nhfdc")) {
    return {
      label: "Direct Concessional Government Loan",
      description: "Low-interest loans disbursed via statutory corporations and state welfare boards."
    };
  }
  return {
    label: "Government-Supported Bank Lending",
    description: "Loans sanctioned by scheduled commercial banks under central ministry guidelines."
  };
}

export function GovernmentLoans() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();

  const initialSearch = searchParams.get("search") || "";
  const initialCategory = searchParams.get("category") || "All";

  const [loans, setLoans] = useState<SchemeDTO[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRetrying, setIsRetrying] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  // Filter states
  const [searchQuery, setSearchQuery] = useState(initialSearch);
  const [selectedCategory, setSelectedCategory] = useState(initialCategory);
  const [selectedAmountRange, setSelectedAmountRange] = useState("all");
  const [selectedBeneficiary, setSelectedBeneficiary] = useState("All Beneficiaries");

  // Pagination state
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 9;

  useEffect(() => {
    document.title = "Government Loan Schemes & Credit Programs | GovSchemes";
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

  const fetchLoans = useCallback(async (signal?: AbortSignal) => {
    try {
      setIsLoading(true);
      setError(null);
      // Fetch records from dedicated government loans API
      const data = await schemesService.getAllLoans({}, signal);
      setLoans(data || []);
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
    fetchLoans(controller.signal);
    return () => {
      controller.abort();
    };
  }, [fetchLoans]);

  const handleRetry = () => {
    setIsRetrying(true);
    fetchLoans();
  };

  const resetFilters = () => {
    setSearchQuery("");
    setSelectedCategory("All");
    setSelectedAmountRange("all");
    setSelectedBeneficiary("All Beneficiaries");
    setCurrentPage(1);
    setSearchParams({});
  };

  // Client-side filtering tailored to financial & credit parameters
  const filteredLoans = useMemo(() => {
    return loans.filter((loan) => {
      // 1. Text Search (title, department, description, key_benefit)
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const matchesTitle = loan.title?.toLowerCase().includes(q);
        const matchesDept = loan.department?.toLowerCase().includes(q);
        const matchesDesc = loan.description?.toLowerCase().includes(q);
        const matchesBenefit = loan.key_benefit?.toLowerCase().includes(q);
        if (!matchesTitle && !matchesDept && !matchesDesc && !matchesBenefit) {
          return false;
        }
      }

      // 2. Loan Category Filter
      if (selectedCategory !== "All") {
        const cat = loan.category?.toLowerCase() || "";
        const target = selectedCategory.toLowerCase();
        if (!cat.includes(target) && target !== cat) {
          return false;
        }
      }

      // 3. Amount Range Filter
      if (selectedAmountRange !== "all") {
        const targetRange = LOAN_AMOUNT_RANGES.find((r) => r.id === selectedAmountRange);
        if (targetRange && targetRange.min !== undefined && targetRange.max !== undefined) {
          const amt = loan.max_loan_amount || 0;
          if (amt < targetRange.min || amt > targetRange.max) {
            return false;
          }
        }
      }

      // 4. Beneficiary Filter
      if (selectedBeneficiary !== "All Beneficiaries") {
        const b = selectedBeneficiary.toLowerCase();
        const fullText = `${loan.title} ${loan.description} ${loan.category} ${JSON.stringify(loan.eligibility_rules || {})}`.toLowerCase();
        if (b.includes("entrepreneur") && !fullText.includes("business") && !fullText.includes("msme") && !fullText.includes("enterprise") && !fullText.includes("vendor") && !fullText.includes("mudra")) {
          return false;
        }
        if (b.includes("farmer") && !fullText.includes("farmer") && !fullText.includes("kisan") && !fullText.includes("agri") && !fullText.includes("animal")) {
          return false;
        }
        if (b.includes("student") && !fullText.includes("student") && !fullText.includes("education") && !fullText.includes("vidya")) {
          return false;
        }
        if (b.includes("women") && !fullText.includes("women") && !fullText.includes("female") && !fullText.includes("stand-up") && !fullText.includes("shg")) {
          return false;
        }
        if (b.includes("artisan") && !fullText.includes("vishwakarma") && !fullText.includes("artisan") && !fullText.includes("vendor") && !fullText.includes("craft")) {
          return false;
        }
        if (b.includes("disabilit") && !fullText.includes("disabilit") && !fullText.includes("differently abled") && !fullText.includes("handicapped")) {
          return false;
        }
      }

      return true;
    });
  }, [loans, searchQuery, selectedCategory, selectedAmountRange, selectedBeneficiary]);

  // Pagination calculation
  const totalPages = Math.ceil(filteredLoans.length / itemsPerPage);
  const paginatedLoans = useMemo(() => {
    const start = (currentPage - 1) * itemsPerPage;
    return filteredLoans.slice(start, start + itemsPerPage);
  }, [filteredLoans, currentPage]);

  const hasActiveFilters = searchQuery !== "" || selectedCategory !== "All" || selectedAmountRange !== "all" || selectedBeneficiary !== "All Beneficiaries";

  return (
    <main className="container mx-auto px-4 py-12 max-w-7xl" role="main">
      {/* Header & Page Purpose */}
      <header className="mb-10 text-center max-w-3xl mx-auto">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-warning-100 text-warning-900 text-xs font-bold mb-3 shadow-xs">
          <Coins className="w-3.5 h-3.5 text-warning-700" />
          Verified Government Credit & Subsidized Loans
        </div>
        <h1 className="text-3xl md:text-5xl font-heading font-bold text-slate-900 tracking-tight mb-4">
          Explore Government Loan Schemes
        </h1>
        <p className="text-base md:text-lg text-slate-600 leading-relaxed">
          Access verified government-backed credit programs, subsidized business loans, student financing, Kisan Credit Cards, and collateral-free credit guarantees.
        </p>

        {/* Live Database Provenance Badge */}
        <div className="flex items-center justify-center gap-4 mt-6 text-xs text-slate-500">
          <span className="flex items-center gap-1.5 font-medium">
            <CheckCircle2 className="w-4 h-4 text-success-600" />
            {loans.length} Verified Credit Programs
          </span>
          <span className="w-1 h-1 rounded-full bg-slate-300"></span>
          <span className="flex items-center gap-1.5 font-medium">
            <ShieldCheck className="w-4 h-4 text-warning-600" />
            Official Lending Portals Verified
          </span>
        </div>
      </header>

      {/* Educational Lending Distinctions Card */}
      <section aria-label="Understanding Government Lending Models" className="mb-8">
        <div className="bg-secondary-50/50 p-5 rounded-lg border border-secondary-200 shadow-2xs space-y-3">
          <div className="flex items-center gap-2 text-secondary-900 font-bold text-sm">
            <Building2 className="w-4 h-4 text-secondary-600 shrink-0" />
            <span>Understanding Government Credit & Lending Structures</span>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3 text-xs text-slate-700">
            <div className="bg-white p-3 rounded-md border border-secondary-200/60 space-y-1">
              <span className="font-bold text-slate-900 block text-[11px]">Bank Lending under Govt Guidelines</span>
              <p className="text-slate-600 leading-relaxed text-[11px]">Sanctioned by commercial and regional rural banks under central norms (e.g. Mudra, PMEGP).</p>
            </div>
            
            <div className="bg-white p-3 rounded-md border border-secondary-200/60 space-y-1">
              <span className="font-bold text-slate-900 block text-[11px]">Credit Guarantee Programs</span>
              <p className="text-slate-600 leading-relaxed text-[11px]">Government acts as guarantor (e.g. CGTMSE), enabling collateral-free bank loans for micro & small enterprises.</p>
            </div>

            <div className="bg-white p-3 rounded-md border border-secondary-200/60 space-y-1">
              <span className="font-bold text-slate-900 block text-[11px]">Interest Subventions & Subsidies</span>
              <p className="text-slate-600 leading-relaxed text-[11px]">Government directly reimburses a portion of interest (e.g. 2%–3% for KCC) or grants upfront margin money.</p>
            </div>

            <div className="bg-white p-3 rounded-md border border-secondary-200/60 space-y-1">
              <span className="font-bold text-slate-900 block text-[11px]">Direct Concessional Credit</span>
              <p className="text-slate-600 leading-relaxed text-[11px]">Direct low-interest lending by statutory apex corporations (e.g. NHFDC, State Differently Abled Boards).</p>
            </div>
          </div>
        </div>
      </section>

      {/* Interactive Search & Filter Controls */}
      <section aria-label="Loan filters" className="bg-white p-5 rounded-lg border border-slate-200 shadow-2xs mb-8 space-y-4">
        {/* Search Bar & Amount Range */}
        <div className="flex flex-col md:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
            <Input
              type="text"
              placeholder="Search loans by name, nodal agency, or trade (e.g., Mudra, PMEGP, KCC, artisan)..."
              value={searchQuery}
              onChange={(e) => {
                setSearchQuery(e.target.value);
                setCurrentPage(1);
              }}
              className="pl-9 h-10 bg-white border-slate-300 focus:border-primary-600 text-sm"
              aria-label="Search loans by keyword"
            />
          </div>

          <div className="flex items-center gap-2">
            <div className="w-full md:w-56">
              <select
                value={selectedAmountRange}
                onChange={(e) => {
                  setSelectedAmountRange(e.target.value);
                  setCurrentPage(1);
                }}
                className="w-full h-10 rounded-md border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-700 focus:outline-none focus:ring-2 focus:ring-primary-600 focus:border-primary-600"
                aria-label="Filter by maximum loan limit"
              >
                {LOAN_AMOUNT_RANGES.map((range) => (
                  <option key={range.id} value={range.id}>
                    {range.label}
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

        {/* Loan Categories Pills */}
        <div className="space-y-1.5 pt-2 border-t border-slate-100">
          <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1">
            <Filter className="w-3 h-3 text-slate-400" /> Loan Purpose & Sector:
          </span>
          <div className="flex items-center gap-1.5 overflow-x-auto pb-1 scrollbar-none">
            {LOAN_CATEGORIES.map((cat) => (
              <button
                key={cat.id}
                type="button"
                onClick={() => {
                  setSelectedCategory(cat.id);
                  setCurrentPage(1);
                }}
                className={`text-xs px-3 py-1.5 rounded-md font-medium transition-colors whitespace-nowrap flex items-center gap-1.5 border ${
                  selectedCategory === cat.id
                    ? "bg-secondary-600 text-white border-secondary-600 font-semibold shadow-2xs"
                    : "bg-white text-slate-700 border-slate-200 hover:bg-slate-50 hover:border-slate-300"
                }`}
              >
                {cat.icon && <cat.icon className="w-3.5 h-3.5" />}
                {cat.label}
              </button>
            ))}
          </div>
        </div>

        {/* Target Beneficiaries */}
        <div className="space-y-1.5 pt-2 border-t border-slate-100">
          <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
            Target Borrowers:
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
            <Loader2 className="w-10 h-10 animate-spin mb-4 text-warning-600" />
            <p className="text-lg font-medium">Loading verified government loan schemes...</p>
          </div>
        )}

        {error && !isLoading && (
          <div className="flex flex-col gap-4 p-6 bg-white rounded-2xl border border-error-200 shadow-sm">
            <Alert
              type="error"
              title="Unable to load government loans"
              message={error.message || "An unexpected error occurred while communicating with the database."}
            />
            <div>
              <Button variant="primary" onClick={handleRetry} disabled={isRetrying} className="flex items-center gap-2">
                {isRetrying ? <Loader2 className="w-4 h-4 animate-spin" /> : <RotateCcw className="w-4 h-4" />}
                Retry Request
              </Button>
            </div>
          </div>
        )}

        {/* Empty State */}
        {!isLoading && !error && filteredLoans.length === 0 && (
          <div className="flex flex-col items-center justify-center p-12 bg-white rounded-2xl border border-slate-200 text-center shadow-sm">
            <div className="w-16 h-16 rounded-2xl bg-amber-50 flex items-center justify-center text-amber-500 mb-4 border border-amber-200">
              <Coins className="w-8 h-8" />
            </div>
            <h3 className="text-xl font-bold text-slate-900 mb-2">No government loan schemes found</h3>
            <p className="text-slate-500 max-w-md mb-6 leading-relaxed text-sm">
              We couldn't find any loan or credit programs matching your criteria. Try adjusting your loan amount range or category filters.
            </p>
            <div className="flex items-center gap-3">
              <Button variant="outline" onClick={resetFilters}>
                Reset Loan Filters
              </Button>
              <Button variant="secondary" onClick={() => navigate("/schemes")}>
                Browse Welfare Schemes Instead
              </Button>
            </div>
          </div>
        )}

        {/* Results Count Summary */}
        {!isLoading && !error && filteredLoans.length > 0 && (
          <div className="flex items-center justify-between pb-2 text-sm text-slate-500">
            <span className="font-medium">
              Showing <strong>{(currentPage - 1) * itemsPerPage + 1}–{Math.min(currentPage * itemsPerPage, filteredLoans.length)}</strong> of <strong>{filteredLoans.length}</strong> government credit schemes
              {selectedCategory !== "All" ? ` in ${selectedCategory}` : ""}
            </span>
            <span className="text-[11px] bg-secondary-50 text-secondary-800 px-2 py-0.5 rounded border border-secondary-200 font-semibold">
              Credit & Loans Only
            </span>
          </div>
        )}

        {/* Loan Cards Grid */}
        {!isLoading && !error && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {paginatedLoans.map((loan) => {
              const mechanism = getCreditMechanism(loan);

              return (
                <Card
                  key={loan.id}
                  className="overflow-hidden border border-slate-200 hover:border-slate-300 transition-colors flex flex-col bg-white rounded-lg shadow-2xs group"
                >
                  <div className="p-5 flex-1 flex flex-col">
                    {/* Top Badges */}
                    <div className="flex items-center justify-between gap-2 mb-2.5">
                      <Badge variant="warning" className="text-[11px] font-semibold bg-secondary-50 text-secondary-800 border-secondary-200">
                        {loan.category}
                      </Badge>
                      {loan.link_status === "verified" ? (
                        <span className="inline-flex items-center gap-1 text-[11px] font-bold text-success-700 bg-success-50 px-2 py-0.5 rounded border border-success-200">
                          <CheckCircle2 className="w-3 h-3 text-success-600" /> Portal Verified
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-[11px] font-medium text-slate-600 bg-slate-50 px-2 py-0.5 rounded border border-slate-200">
                          <Info className="w-3 h-3 text-slate-400" /> Guidelines Verified
                        </span>
                      )}
                    </div>

                    {/* Title & Nodal Authority */}
                    <h3 className="text-base font-bold text-slate-900 group-hover:text-primary-700 transition-colors line-clamp-2 mb-1 leading-snug">
                      <Link to={`/loans/${loan.id}`} className="hover:underline">
                        {loan.title}
                      </Link>
                    </h3>
                    <p className="text-xs text-slate-500 font-medium mb-3 line-clamp-1">
                      {loan.department} {loan.jurisdiction ? `• ${loan.jurisdiction}` : ""}
                    </p>

                    {/* Maximum Loan Limit Callout Box */}
                    <div className="bg-secondary-50/70 p-3 rounded-md border border-secondary-200/80 mb-3 space-y-0.5">
                      <div className="flex items-center justify-between">
                        <span className="text-[10px] font-bold text-secondary-800 uppercase tracking-wider">
                          Maximum Loan Limit:
                        </span>
                        <span className="text-[10px] bg-white text-secondary-800 font-bold px-1.5 py-0.2 rounded border border-secondary-200">
                          Verified
                        </span>
                      </div>
                      <p className="text-base font-bold text-slate-900">
                        {formatLoanAmount(loan.max_loan_amount)}
                      </p>
                    </div>

                    {/* Credit Mechanism Tag */}
                    <div className="mb-3 px-2.5 py-1.5 rounded-md bg-slate-50 border border-slate-100 text-[11px] text-slate-700 flex items-start gap-1.5">
                      <Building2 className="w-3.5 h-3.5 text-secondary-700 shrink-0 mt-0.5" />
                      <div>
                        <span className="font-bold text-slate-900">{mechanism.label}:</span>{" "}
                        <span className="text-slate-600">{mechanism.description}</span>
                      </div>
                    </div>

                    {/* Description */}
                    <p className="text-xs text-slate-600 leading-relaxed line-clamp-2 mb-3">
                      {loan.description}
                    </p>

                    {/* Verified Interest Rate Note */}
                    <div className="mt-auto pt-2.5 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500 mb-4">
                      <span>Interest / Subvention:</span>
                      <span className="font-semibold text-slate-800">
                        {loan.key_benefit?.includes("%") ? loan.key_benefit : "As per official lending guidelines"}
                      </span>
                    </div>

                    {/* Actions */}
                    <div className="pt-2 border-t border-slate-100 flex items-center justify-between gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        className="text-xs flex-1 justify-center bg-white hover:bg-slate-50 border-slate-300"
                        onClick={() => navigate(`/loans/${loan.id}`)}
                      >
                        View Details <ArrowRight className="w-3.5 h-3.5 ml-1" />
                      </Button>

                      {loan.is_direct_apply && (loan.official_application_url || loan.official_url) ? (
                        <Button
                          size="sm"
                          className="text-xs flex-1 justify-center shadow-2xs bg-primary-600 hover:bg-primary-700 text-white"
                          onClick={() => window.open(loan.official_application_url || loan.official_url, "_blank", "noopener,noreferrer")}
                          aria-label={`Apply on official portal for ${loan.title}`}
                        >
                          Official Portal <ExternalLink className="w-3 h-3 ml-1" />
                        </Button>
                      ) : (
                        <Button
                          variant="secondary"
                          size="sm"
                          className="text-xs flex-1 justify-center"
                          onClick={() => navigate(`/enquiry/${loan.id}`)}
                        >
                          Branch Guidance
                        </Button>
                      )}
                    </div>
                  </div>
                </Card>
              );
            })}
          </div>
        )}

        {/* Pagination Controls */}
        {!isLoading && !error && totalPages > 1 && (
          <nav aria-label="Loans pagination" className="flex items-center justify-center gap-2 pt-6">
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
