import { Link } from "react-router-dom";
import { ArrowLeft, Shield } from "lucide-react";

export function PrivacyPolicy() {
  return (
    <div className="gov-container py-12 max-w-4xl">
      <Link to="/" className="inline-flex items-center text-sm font-medium text-slate-600 hover:text-primary-600 mb-6 transition-colors">
        <ArrowLeft className="w-4 h-4 mr-2" /> Back to Home
      </Link>

      <div className="bg-white rounded-[var(--radius-card)] border border-slate-200 shadow-sm p-8 md:p-12 space-y-8">
        <div className="border-b border-slate-100 pb-6">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary-50 text-primary-700 text-xs font-semibold uppercase tracking-wider mb-4">
            <Shield className="w-3.5 h-3.5" /> Privacy & Security
          </div>
          <h1 className="text-3xl md:text-4xl font-heading font-bold text-slate-900 tracking-tight">Privacy Policy</h1>
          <p className="text-sm text-slate-500 mt-2">Last updated: October 2026</p>
        </div>

        <section className="space-y-4 text-slate-600 leading-relaxed">
          <h2 className="text-xl font-bold text-slate-900">1. Information We Collect</h2>
          <p>
            GovSchemes collects minimal user data necessary to provide recommendation matches and facilitate on-site inquiries:
          </p>
          <ul className="list-disc pl-6 space-y-2">
            <li><strong>Eligibility Matching Data:</strong> Demographic inputs including age, state, annual income range, occupation, and social category provided via the eligibility calculator. This information is processed in-memory for matching calculation and is not sold or shared with commercial third parties.</li>
            <li><strong>Enquiry Contact Information:</strong> Full name, telephone contact number, optional email address, and location provided when a citizen explicitly requests assistance through an enquiry form.</li>
          </ul>
        </section>

        <section className="space-y-4 text-slate-600 leading-relaxed">
          <h2 className="text-xl font-bold text-slate-900">2. How Your Data Is Handled</h2>
          <p>
            Information submitted through on-site enquiries is encrypted and stored in secure PostgreSQL databases. It is accessed solely by authorized administrative personnel to contact the applicant regarding relevant schemes.
          </p>
        </section>

        <section className="space-y-4 text-slate-600 leading-relaxed">
          <h2 className="text-xl font-bold text-slate-900">3. Direct Apply and Third-Party Links</h2>
          <p>
            When utilizing "Apply on Official Portal" links, users are redirected to genuine government portals (.gov.in or .nic.in domains) or approved financial institution websites. We do not transmit citizen credentials to third-party portals without consent.
          </p>
        </section>

        <section className="space-y-4 text-slate-600 leading-relaxed">
          <h2 className="text-xl font-bold text-slate-900">4. Contact & Data Deletion</h2>
          <p>
            Citizens may request deletion or inspection of any submitted enquiry records at any time by contacting our administrative desk.
          </p>
        </section>
      </div>
    </div>
  );
}
