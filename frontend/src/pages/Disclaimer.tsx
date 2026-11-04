import { Link } from "react-router-dom";
import { ArrowLeft, AlertTriangle } from "lucide-react";

export function Disclaimer() {
  return (
    <div className="gov-container py-12 max-w-4xl">
      <Link to="/" className="inline-flex items-center text-sm font-medium text-slate-600 hover:text-primary-600 mb-6 transition-colors">
        <ArrowLeft className="w-4 h-4 mr-2" /> Back to Home
      </Link>

      <div className="bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm p-8 md:p-12 space-y-8">
        <div className="border-b border-slate-100 pb-6">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-warning-50 text-warning-800 text-xs font-semibold uppercase tracking-wider mb-4 border border-warning-200">
            <AlertTriangle className="w-3.5 h-3.5 text-warning-600" /> Non-Government Disclaimer
          </div>
          <h1 className="text-3xl md:text-4xl font-heading font-bold text-slate-900 tracking-tight">Official Disclaimer</h1>
          <p className="text-sm text-slate-500 mt-2">Transparency & Public Notice</p>
        </div>

        <section className="space-y-4 text-slate-600 leading-relaxed bg-slate-50 p-6 rounded-xl border border-slate-200">
          <h2 className="text-xl font-bold text-slate-900">Non-Affiliation Notice</h2>
          <p className="text-slate-700 font-medium">
            GovSchemes is an independent technological platform developed to assist citizens in discovering public assistance programs. <strong>This website is NOT an official government portal, and is NOT affiliated with, sponsored by, or operated by the Government of India or the Government of Tamil Nadu.</strong>
          </p>
        </section>

        <section className="space-y-4 text-slate-600 leading-relaxed">
          <h2 className="text-xl font-bold text-slate-900">Source of Information & Verification</h2>
          <p>
            All scheme descriptions, benefits, required documentation, and rules compiled on this website are aggregated from published public records, official gazettes, department portals (such as india.gov.in, myscheme.gov.in, pmaymis.gov.in, mudra.org.in), and public sector bank literature. Every individual scheme record contains a traceable source link.
          </p>
        </section>

        <section className="space-y-4 text-slate-600 leading-relaxed">
          <h2 className="text-xl font-bold text-slate-900">Official Applications</h2>
          <p>
            Citizens are strongly encouraged to verify all deadlines and criteria directly through the official department links provided under each scheme's "Apply on Official Portal" section.
          </p>
        </section>
      </div>
    </div>
  );
}
