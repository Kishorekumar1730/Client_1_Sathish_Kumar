import { useParams, Link, useNavigate, useLocation } from "react-router-dom";
import { useState, useEffect } from "react";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Alert } from "../components/ui/Alert";
import { 
  FileText, 
  CheckCircle2, 
  AlertTriangle, 
  ExternalLink, 
  ArrowLeft, 
  Loader2,
  Coins,
  Building2,
  Info,
  Banknote,
  ShieldCheck
} from "lucide-react";
import { StartTrackingModal } from "../components/tracking/StartTrackingModal";
import { schemesService, type SchemeDTO } from "../services/schemesService";
import type { ApiError } from "../services/apiClient";

function formatLoanAmount(amount?: number | null): string {
  if (!amount || amount <= 0) return "Not available in verified sources";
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

function getCreditMechanism(loan: SchemeDTO): { label: string; description: string } {
  const title = (loan.title || "").toLowerCase();
  const desc = (loan.description || "").toLowerCase();
  
  if (title.includes("guarantee") || desc.includes("guarantee") || title.includes("cgtmse")) {
    return {
      label: "Collateral-Free Credit Guarantee",
      description: "Government guarantees loan repayment to commercial lending institutions without requiring third-party collateral."
    };
  }
  if (title.includes("subsidy") || desc.includes("subvention") || desc.includes("subsidy") || title.includes("clss") || title.includes("pmegp")) {
    return {
      label: "Capital / Interest Subsidized Credit",
      description: "Government reimburses upfront capital subsidy or ongoing interest subvention directly to the borrower's loan account."
    };
  }
  if (title.includes("kisan") || title.includes("kcc")) {
    return {
      label: "Subsidized Working Capital (KCC)",
      description: "Concessional agricultural credit at 4%–7% p.a. with prompt repayment incentives for farmers and allied producers."
    };
  }
  if (title.includes("differently abled") || title.includes("nhfdc")) {
    return {
      label: "Direct Concessional Government Loan",
      description: "Low-interest loans disbursed via statutory welfare apex corporations and state channelizing agencies."
    };
  }
  return {
    label: "Government Supported Credit Line",
    description: "Financing extended through scheduled commercial banks and financial institutions under sovereign program terms."
  };
}

export function SchemeDetails() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const location = useLocation();

  const isLoanRoute = location.pathname.startsWith("/loan");
  const [scheme, setScheme] = useState<SchemeDTO | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);
  const [showTrackingModal, setShowTrackingModal] = useState(false);

  useEffect(() => {
    let isMounted = true;
    const controller = new AbortController();
    if (!id) return;

    const fetchScheme = async () => {
      try {
        setIsLoading(true);
        setError(null);
        const data = isLoanRoute 
          ? await schemesService.getLoan(id, controller.signal)
          : await schemesService.getScheme(id, controller.signal);
        if (isMounted) {
          setScheme(data);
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

    fetchScheme();
    return () => {
      isMounted = false;
      controller.abort();
    };
  }, [id]);

  const isLoan = isLoanRoute || scheme?.type === "loan";

  useEffect(() => {
    if (scheme) {
      document.title = `${scheme.title} | ${isLoan ? "Government Loans" : "Government Schemes"} | GovSchemes`;
    }
  }, [scheme, isLoan]);

  if (isLoading) {
    return (
      <div className="container mx-auto px-4 py-24 flex flex-col items-center justify-center text-slate-500">
        <Loader2 className="w-10 h-10 animate-spin mb-4 text-primary-500" />
        <p className="text-sm font-medium">Loading details from verified government records...</p>
      </div>
    );
  }

  if (error || !scheme) {
    return (
      <div className="container mx-auto px-4 py-16 max-w-2xl">
        <Alert 
          type="error" 
          title={isLoan ? "Unable to load loan details" : "Unable to load scheme details"} 
          message={error?.message || "The requested record was not found in verified database records."} 
        />
        <Button onClick={() => navigate(isLoan ? "/loans" : "/schemes")} className="mt-6" variant="outline">
          <ArrowLeft className="w-4 h-4 mr-2" /> Back to {isLoan ? "Government Loans" : "Browse Schemes"}
        </Button>
      </div>
    );
  }

  // Use actual data from backend
  const benefits = scheme.benefits && scheme.benefits.length > 0 
    ? scheme.benefits 
    : [scheme.key_benefit || (isLoan ? "Concessional credit and government financial guarantee." : "Financial grant and welfare support.")]; 
  
  // Format eligibility rules into readable strings
  const formatEligibility = (rules: any) => {
    if (!rules || Object.keys(rules).length === 0) return ["Must match general program eligibility requirements."];
    const formatted: string[] = [];
    if (rules.min_age || rules.max_age) formatted.push(`Age: ${rules.min_age || 0} to ${rules.max_age || "No upper limit"} years`);
    if (rules.max_income) formatted.push(`Annual Income Ceiling: Up to ₹${rules.max_income.toLocaleString()}`);
    if (rules.genders && rules.genders.length > 0) formatted.push(`Target Beneficiary Gender: ${rules.genders.join(", ")}`);
    if (rules.social_categories && rules.social_categories.length > 0) formatted.push(`Social Category: ${rules.social_categories.join(", ")}`);
    if (rules.occupations && rules.occupations.length > 0) formatted.push(`Target Occupation: ${rules.occupations.join(", ")}`);
    return formatted.length > 0 ? formatted : ["Must match general program eligibility requirements."];
  };
  
  const eligibility = formatEligibility((scheme as any).eligibility_rules); 
  const documents = scheme.required_documents && scheme.required_documents.length > 0 
    ? scheme.required_documents 
    : isLoan 
      ? ["Aadhaar & PAN Card (KYC)", "Proof of Business / Agricultural Land / Admission", "Bank Statement (Last 6 Months)", "Project Proposal / Quotation"]
      : ["Aadhaar Card (Identity Proof)", "Income / Community Certificate", "Bank Account Passbook Copy", "Proof of Residence"];

  const creditMechanism = isLoan ? getCreditMechanism(scheme) : null;
  const backRoute = isLoan ? "/loans" : "/schemes";
  const backLabel = isLoan ? "Back to Government Loans" : "Back to Browse Schemes";

  return (
    <div className="gov-container py-8 max-w-6xl">
      {/* Navigation Breadcrumb */}
      <nav aria-label="Breadcrumb" className="flex items-center gap-2 mb-6 text-sm">
        <Link 
          to={backRoute} 
          className="inline-flex items-center font-medium text-slate-600 hover:text-primary-600 transition-colors"
        >
          <ArrowLeft className="w-4 h-4 mr-1.5" /> {backLabel}
        </Link>
        <span className="text-slate-300">/</span>
        <span className="text-slate-500 font-medium truncate max-w-md">{scheme.title}</span>
      </nav>

      {/* Main Scheme / Loan Header Card */}
      <div className="bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm p-6 md:p-8 mb-6">
        <div className="flex flex-wrap items-center gap-2 mb-3">
          <Badge variant={isLoan ? "warning" : "info"} className="font-semibold text-xs">
            {scheme.category}
          </Badge>

          {isLoan && (
            <span className="inline-flex items-center gap-1 text-xs font-semibold text-amber-900 bg-amber-50 px-2.5 py-0.5 rounded border border-amber-200">
              <Coins className="w-3.5 h-3.5 text-amber-700" /> Credit / Loan Program
            </span>
          )}

          {scheme.jurisdiction && (
            <span className="text-xs font-medium text-slate-600 bg-slate-100 px-2.5 py-0.5 rounded">
              {scheme.jurisdiction}
            </span>
          )}

          {scheme.link_status === "verified" ? (
            <span className="inline-flex items-center gap-1 text-xs font-semibold text-success-800 bg-success-50 px-2.5 py-0.5 rounded border border-success-200 sm:ml-auto">
              <CheckCircle2 className="w-3.5 h-3.5 text-success-600" /> Portal Verified
            </span>
          ) : (
            <span className="inline-flex items-center gap-1 text-xs font-semibold text-slate-600 bg-slate-100 px-2.5 py-0.5 rounded border border-slate-200 sm:ml-auto">
              <Info className="w-3.5 h-3.5 text-slate-500" /> Guidelines Verified
            </span>
          )}
        </div>

        <h1 className="text-2xl md:text-3xl font-heading font-bold text-slate-900 mb-2 leading-tight">
          {scheme.title}
        </h1>
        <p className="text-sm text-slate-600 font-medium mb-4 flex items-center gap-1.5">
          <Building2 className="w-4 h-4 text-slate-400 shrink-0" />
          {scheme.department}
        </p>
        <p className="text-base text-slate-700 leading-relaxed max-w-4xl">
          {scheme.description}
        </p>
      </div>

      {/* Dedicated Loan Financial Specifications Banner (If Loan) */}
      {isLoan && (
        <div className="bg-white rounded-[var(--radius-card)] border border-amber-200/90 shadow-sm p-6 mb-6">
          <h2 className="text-xs font-bold uppercase tracking-wider text-amber-900 mb-4 flex items-center gap-2">
            <Banknote className="w-4 h-4 text-amber-700" /> Documented Credit & Financial Specifications
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-4">
            <div className="bg-amber-50/50 p-4 rounded border border-amber-100">
              <span className="text-xs text-slate-500 font-medium block mb-1">Maximum Loan Amount:</span>
              <span className="text-xl font-bold text-slate-900 font-heading">
                {formatLoanAmount(scheme.max_loan_amount)}
              </span>
            </div>
            <div className="bg-amber-50/50 p-4 rounded border border-amber-100">
              <span className="text-xs text-slate-500 font-medium block mb-1">Interest / Subvention:</span>
              <span className="text-sm font-bold text-slate-800">
                {scheme.key_benefit?.includes("%") ? scheme.key_benefit : "As per official lending guidelines"}
              </span>
            </div>
            <div className="bg-amber-50/50 p-4 rounded border border-amber-100">
              <span className="text-xs text-slate-500 font-medium block mb-1">Credit Mechanism:</span>
              <span className="text-xs font-bold text-amber-950">
                {creditMechanism?.label}
              </span>
            </div>
          </div>

          <div className="p-3.5 bg-slate-50 rounded border border-slate-200 text-xs text-slate-700 space-y-1">
            <p className="font-semibold flex items-center gap-1.5 text-slate-900">
              <Building2 className="w-4 h-4 text-slate-600 shrink-0" />
              Lending Partner Disclosure:
            </p>
            <p className="leading-relaxed">
              This loan is extended by scheduled commercial banks, regional rural banks (RRBs), or authorized financial institutions under Government of India/State credit guidelines and guarantee coverage. The government does not disburse loan cash directly from administrative counters.
            </p>
          </div>
        </div>
      )}

      {/* Two-Column Responsive Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Core Scheme Details (8 cols) */}
        <div className="lg:col-span-8 space-y-6">
          
          {/* Key Benefits */}
          <section className="bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm p-6 md:p-7">
            <h2 className="text-lg font-heading font-bold text-slate-900 mb-4 flex items-center gap-2">
              <CheckCircle2 className="text-success-600 w-5 h-5 shrink-0" /> 
              {isLoan ? "Loan Features & Financial Benefits" : "Key Benefits & Welfare Assistance"}
            </h2>
            <ul className="space-y-3">
              {benefits.map((b, i) => (
                <li key={i} className="flex items-start gap-3">
                  <span className="w-2 h-2 rounded-full bg-primary-600 mt-2 shrink-0" />
                  <span className="text-slate-700 text-sm leading-relaxed">{b}</span>
                </li>
              ))}
            </ul>
          </section>

          {/* Eligibility Criteria */}
          <section className="bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm p-6 md:p-7">
            <h2 className="text-lg font-heading font-bold text-slate-900 mb-4 flex items-center gap-2">
              <AlertTriangle className="text-warning-600 w-5 h-5 shrink-0" /> Eligibility Criteria
            </h2>
            <ul className="space-y-3">
              {eligibility.map((e, i) => (
                <li key={i} className="flex items-start gap-3">
                  <span className="w-2 h-2 rounded-full bg-warning-500 mt-2 shrink-0" />
                  <span className="text-slate-700 text-sm leading-relaxed">{e}</span>
                </li>
              ))}
            </ul>
          </section>

          {/* Required Documents */}
          <section className="bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm p-6 md:p-7">
            <h2 className="text-lg font-heading font-bold text-slate-900 mb-4 flex items-center gap-2">
              <FileText className="text-primary-600 w-5 h-5 shrink-0" /> Required Verification Documents
            </h2>
            <p className="text-xs text-slate-500 mb-4">
              Ensure you have original and attested copies of these documents ready before initiating application.
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {documents.map((d, i) => (
                <div key={i} className="flex items-start gap-2.5 text-xs text-slate-800 p-3 bg-slate-50 rounded border border-slate-200">
                  <FileText className="w-4 h-4 text-slate-400 shrink-0 mt-0.5" />
                  <span className="font-medium leading-relaxed">{d}</span>
                </div>
              ))}
            </div>
          </section>

          {/* Step-by-Step Application Procedure */}
          <section className="bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm p-6 md:p-7">
            <h2 className="text-lg font-heading font-bold text-slate-900 mb-3 flex items-center gap-2">
              <Info className="text-slate-700 w-5 h-5 shrink-0" /> Step-by-Step Application Procedure
            </h2>
            <div className="space-y-4 text-sm text-slate-700">
              <div className="flex items-start gap-3">
                <span className="w-6 h-6 rounded-full bg-primary-100 text-primary-800 font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">
                  1
                </span>
                <div>
                  <h3 className="font-bold text-slate-900 text-sm">Review Requirements & Guidelines</h3>
                  <p className="text-xs text-slate-600 mt-0.5 leading-relaxed">
                    Verify that your age, social category, income level, and target occupation satisfy the criteria outlined above.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3">
                <span className="w-6 h-6 rounded-full bg-primary-100 text-primary-800 font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">
                  2
                </span>
                <div>
                  <h3 className="font-bold text-slate-900 text-sm">Prepare Supporting Records</h3>
                  <p className="text-xs text-slate-600 mt-0.5 leading-relaxed">
                    Assemble digital scans or physical copies of your KYC proof, income certificate, bank passbook, and project/academic records.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3">
                <span className="w-6 h-6 rounded-full bg-primary-100 text-primary-800 font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">
                  3
                </span>
                <div>
                  <h3 className="font-bold text-slate-900 text-sm">
                    {scheme.is_direct_apply ? "Submit on Official Portal" : "Submit via Participating Branch or Office"}
                  </h3>
                  <p className="text-xs text-slate-600 mt-0.5 leading-relaxed">
                    {scheme.is_direct_apply 
                      ? "Navigate to the official government portal using the link on the right to complete online form submission and track your application ID."
                      : "Visit the designated district welfare office, common service center (CSC/e-Sevai), or partner bank branch with your verified application documents."}
                  </p>
                </div>
              </div>
            </div>
          </section>

        </div>

        {/* Right Sidebar: Action & Source Traceability (4 cols) */}
        <aside className="lg:col-span-4 space-y-6 lg:sticky lg:top-20">
          
          {/* Action Card: Application Pathway */}
          <div className="bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm p-6">
            <h2 className="text-base font-heading font-bold text-slate-900 mb-2">
              Official Application & Tracking
            </h2>

            {scheme.is_direct_apply && (scheme.official_application_url || scheme.official_url) ? (
              <div className="space-y-3">
                <p className="text-xs text-slate-600 leading-relaxed">
                  Direct citizen submission is available on the verified official portal administered by {scheme.department || "the government"}.
                </p>
                
                <Button 
                  className="w-full h-10 text-sm font-semibold flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white" 
                  onClick={() => setShowTrackingModal(true)}
                >
                  <ShieldCheck className="w-4 h-4" /> Start Application Tracking
                </Button>

                <Button 
                  variant="outline"
                  size="sm"
                  className="w-full h-9 text-xs font-medium flex items-center justify-center gap-1.5 text-slate-600" 
                  onClick={() => window.open(scheme.official_application_url || scheme.official_url, "_blank", "noopener,noreferrer")}
                >
                  Visit Official Portal Directly <ExternalLink className="w-3.5 h-3.5" />
                </Button>

                <p className="text-[11px] text-slate-500 leading-normal">
                  Opens the official government department portal in a new tab. GovSchemes provides assisted tracking and does not mediate or charge fees.
                </p>
              </div>
            ) : (
              <div className="space-y-3">
                <div className="p-3 bg-slate-50 rounded border border-slate-200 text-xs text-slate-700 leading-relaxed">
                  <p className="font-semibold text-slate-900 mb-1">In-Person / Offline Processing:</p>
                  {scheme.verification_notes || (isLoan 
                    ? "Applications are submitted through participating commercial banks, RRBs, or district credit societies. An online citizen submission portal is not available."
                    : "Citizen applications are processed through designated district administration offices, block development counters, or state e-Sevai centers.")}
                </div>

                <Button 
                  className="w-full h-10 text-sm font-semibold flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white" 
                  onClick={() => setShowTrackingModal(true)}
                >
                  <ShieldCheck className="w-4 h-4" /> Track Offline / Branch Application
                </Button>

                <Button 
                  variant="outline"
                  className="w-full h-9 text-xs font-semibold" 
                  onClick={() => navigate(`/enquiry/${scheme.id}`)}
                >
                  Submit Guidance Enquiry
                </Button>

                <p className="text-[11px] text-slate-500 leading-normal">
                  Track your offline document submission or submit an enquiry to identify the correct local district counter.
                </p>
              </div>
            )}
          </div>

          {/* Official Source Provenance & Verification Card */}
          <div className="bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm p-6 space-y-4 text-xs text-slate-600">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <span className="font-bold text-slate-900 text-sm">Source Verification</span>
              <Badge variant={scheme.link_status === 'verified' ? 'success' : scheme.link_status === 'info_only' ? 'info' : 'warning'}>
                {scheme.link_status === 'verified' ? 'Portal Verified' : scheme.link_status === 'info_only' ? 'Guidelines Verified' : 'Under Review'}
              </Badge>
            </div>

            {/* Official Information Source */}
            <div className="space-y-1">
              <span className="font-semibold text-slate-800 block">Official Information Source:</span>
              {scheme.official_information_url || scheme.source_url || scheme.official_url ? (
                <a 
                  href={scheme.official_information_url || scheme.source_url || scheme.official_url} 
                  target="_blank" 
                  rel="noopener noreferrer" 
                  className="text-primary-600 hover:text-primary-700 hover:underline break-all inline-flex items-center gap-1 font-medium text-xs"
                >
                  {scheme.source_name || "Official Government Guidelines"} <ExternalLink className="w-3 h-3 shrink-0" />
                </a>
              ) : (
                <span className="text-slate-400 italic block text-xs">
                  Not available in verified sources
                </span>
              )}
            </div>

            {/* Official Application Portal Link */}
            <div className="space-y-1">
              <span className="font-semibold text-slate-800 block">Official Application Portal:</span>
              {scheme.official_application_url ? (
                <a 
                  href={scheme.official_application_url} 
                  target="_blank" 
                  rel="noopener noreferrer" 
                  className="text-primary-600 hover:text-primary-700 hover:underline break-all inline-flex items-center gap-1 font-medium text-xs"
                >
                  {scheme.official_application_url} <ExternalLink className="w-3 h-3 shrink-0" />
                </a>
              ) : (
                <span className="text-slate-400 italic block text-xs">
                  Processed in-person / via bank branch
                </span>
              )}
            </div>

            {/* Audit Details */}
            <div className="pt-3 border-t border-slate-100 text-[11px] text-slate-500 space-y-1.5">
              <div>
                <span className="font-semibold text-slate-700">Last Verified: </span> 
                {scheme.last_verified_at ? new Date(scheme.last_verified_at).toLocaleDateString() : (scheme.last_checked_at ? new Date(scheme.last_checked_at).toLocaleDateString() : "Active Record")}
              </div>
              {scheme.final_redirect_url && (
                <div>
                  <span className="font-semibold text-slate-700">Verified URL: </span> 
                  <span className="break-all">{scheme.final_redirect_url}</span>
                </div>
              )}
            </div>

            {/* Institutional Disclaimer */}
            <div className="pt-3 border-t border-slate-100 text-[11px] text-slate-500 leading-normal">
              <strong>Public Notice:</strong> GovSchemes is an independent public-interest informational guide. We never charge citizens or solicit application fees.
            </div>
          </div>

        </aside>
      </div>

      {/* Start Tracking Modal */}
      {scheme && (
        <StartTrackingModal
          isOpen={showTrackingModal}
          onClose={() => setShowTrackingModal(false)}
          schemeId={typeof scheme.id === "string" ? parseInt(scheme.id, 10) : scheme.id}
          schemeTitle={scheme.title}
          department={scheme.department}
          targetPortalUrl={scheme.official_application_url || scheme.official_url}
        />
      )}
    </div>
  );
}

