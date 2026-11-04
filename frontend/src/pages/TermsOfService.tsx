import { Link } from "react-router-dom";
import { ArrowLeft, FileText } from "lucide-react";

export function TermsOfService() {
  return (
    <div className="gov-container py-12 max-w-4xl">
      <Link to="/" className="inline-flex items-center text-sm font-medium text-slate-600 hover:text-primary-600 mb-6 transition-colors">
        <ArrowLeft className="w-4 h-4 mr-2" /> Back to Home
      </Link>

      <div className="bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm p-8 md:p-12 space-y-8">
        <div className="border-b border-slate-100 pb-6">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-slate-100 text-slate-700 text-xs font-semibold uppercase tracking-wider mb-4">
            <FileText className="w-3.5 h-3.5" /> Platform Terms
          </div>
          <h1 className="text-3xl md:text-4xl font-heading font-bold text-slate-900 tracking-tight">Terms of Service</h1>
          <p className="text-sm text-slate-500 mt-2">Effective: October 2026</p>
        </div>

        <section className="space-y-4 text-slate-600 leading-relaxed">
          <h2 className="text-xl font-bold text-slate-900">1. Acceptance of Terms</h2>
          <p>
            By accessing or using the GovSchemes portal, you agree to comply with and be bound by these terms. If you do not agree to these terms, please refrain from using the platform.
          </p>
        </section>

        <section className="space-y-4 text-slate-600 leading-relaxed">
          <h2 className="text-xl font-bold text-slate-900">2. Scope of Services</h2>
          <p>
            GovSchemes is an independent informational and recommendation aggregator that compiles publicly available schemes and credit programs published by Central and State Government departments and banking institutions.
          </p>
        </section>

        <section className="space-y-4 text-slate-600 leading-relaxed">
          <h2 className="text-xl font-bold text-slate-900">3. No Guarantee of Scheme Approval or Loan Sanction</h2>
          <p>
            Recommendation scores and eligibility indications on this platform are computed strictly for exploratory screening. Final eligibility, loan approval, subsidy sanction, and disbursement are solely at the statutory discretion of the respective government authorities or lending banks.
          </p>
        </section>

        <section className="space-y-4 text-slate-600 leading-relaxed">
          <h2 className="text-xl font-bold text-slate-900">4. User Obligations</h2>
          <p>
            Users agree to provide truthful and accurate information when submitting inquiries and not to misuse automated scraping or attack mechanisms against the portal.
          </p>
        </section>
      </div>
    </div>
  );
}
