
import { Link } from "react-router-dom";
import { Landmark, ShieldCheck } from "lucide-react";

export function Footer() {
  return (
    <footer className="bg-navy-950 text-slate-300 border-t border-navy-800">
      <div className="gov-container py-12 md:py-16">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-10">
          {/* Brand & Mission */}
          <div className="md:col-span-1 space-y-4">
            <Link to="/" className="flex items-center gap-2.5 text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-500 rounded-md group w-fit">
              <div className="bg-primary-600 p-2 rounded-md group-hover:bg-primary-500 transition-colors">
                <Landmark className="h-5 w-5 text-white" />
              </div>
              <span className="font-heading font-extrabold text-xl tracking-tight text-white">GovSchemes</span>
            </Link>
            <p className="text-xs text-slate-400 leading-relaxed">
              National Government Schemes & Credit Discovery Platform. Helping citizens discover and verify eligibility for central and state public assistance programs.
            </p>
            <div className="pt-2 flex items-center gap-2 text-xs text-slate-400">
              <ShieldCheck className="w-4 h-4 text-success-400 shrink-0" />
              <span>100% Free Public Information Gateway</span>
            </div>
          </div>
          
          {/* Welfare Schemes */}
          <div>
            <h4 className="text-sm font-bold text-white uppercase tracking-wider mb-4 border-b border-navy-800 pb-2">
              Welfare Schemes
            </h4>
            <ul className="space-y-2.5 text-xs text-slate-400">
              <li><Link to="/schemes" className="hover:text-white transition-colors">Scholarships & Education</Link></li>
              <li><Link to="/schemes" className="hover:text-white transition-colors">Agriculture & Farming Grants</Link></li>
              <li><Link to="/schemes" className="hover:text-white transition-colors">Housing & Urban Subsidies</Link></li>
              <li><Link to="/schemes" className="hover:text-white transition-colors">Women & Child Welfare</Link></li>
              <li><Link to="/schemes" className="hover:text-white transition-colors">Senior Citizen Pensions</Link></li>
              <li><Link to="/schemes" className="hover:text-white transition-colors">Disability (PwD) Assistance</Link></li>
            </ul>
          </div>

          {/* Credit & Loans */}
          <div>
            <h4 className="text-sm font-bold text-white uppercase tracking-wider mb-4 border-b border-navy-800 pb-2">
              Government Loans
            </h4>
            <ul className="space-y-2.5 text-xs text-slate-400">
              <li><Link to="/loans" className="hover:text-white transition-colors">Business & MSME Loans</Link></li>
              <li><Link to="/loans" className="hover:text-white transition-colors">Kisan Credit Card (KCC)</Link></li>
              <li><Link to="/loans" className="hover:text-white transition-colors">Mudra & Micro-Credit</Link></li>
              <li><Link to="/loans" className="hover:text-white transition-colors">Credit Guarantee Schemes</Link></li>
              <li><Link to="/loans" className="hover:text-white transition-colors">Higher Education Loans</Link></li>
              <li><Link to="/eligibility" className="hover:text-white transition-colors font-semibold text-primary-300">Check Eligibility Calculator</Link></li>
            </ul>
          </div>

          {/* Legal & Transparency */}
          <div>
            <h4 className="text-sm font-bold text-white uppercase tracking-wider mb-4 border-b border-navy-800 pb-2">
              Transparency & Legal
            </h4>
            <div className="p-3 bg-navy-900 rounded-md border border-navy-800 text-[11px] text-slate-300 mb-4 leading-relaxed">
              <strong>Official Notice:</strong> GovSchemes is an independent informational guide. We never charge citizens fees or request bank OTPs.
            </div>
            <ul className="space-y-2 text-xs text-slate-400">
              <li><Link to="/disclaimer" className="hover:text-white transition-colors text-warning-400 font-medium">Official Disclaimer</Link></li>
              <li><Link to="/privacy" className="hover:text-white transition-colors">Privacy Policy</Link></li>
              <li><Link to="/terms" className="hover:text-white transition-colors">Terms of Service</Link></li>
              <li><Link to="/admin/login" className="hover:text-white transition-colors">Department Admin Portal</Link></li>
            </ul>
          </div>
        </div>
        
        {/* Bottom Bar */}
        <div className="mt-12 pt-8 border-t border-navy-800/80 flex flex-col md:flex-row items-center justify-between gap-4 text-xs text-slate-400">
          <p>
            © {new Date().getFullYear()} GovSchemes Portal. Verified Public Data Service.
          </p>
          <p className="text-[11px] text-slate-400">
            Official government scheme details are verified with published gazettes and department portals.
          </p>
        </div>
      </div>
    </footer>
  );
}

