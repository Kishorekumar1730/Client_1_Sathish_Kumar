import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Button } from "../components/ui/Button";
import { Card, CardHeader, CardTitle, CardContent } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";
import { 
  Search, 
  ArrowRight, 
  GraduationCap, 
  Briefcase, 
  Home as HomeIcon, 
  HeartHandshake,
  Tractor,
  ShieldCheck, 
  CheckCircle2, 
  Building2, 
  Coins
} from "lucide-react";

export function Home() {
  const navigate = useNavigate();
  const [keyword, setKeyword] = useState("");
  
  useEffect(() => {
    document.title = "GovSchemes | National Government Schemes & Credit Discovery Platform";
  }, []);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (keyword.trim()) {
      navigate(`/schemes?search=${encodeURIComponent(keyword.trim())}`);
    } else {
      navigate("/schemes");
    }
  };

  return (
    <div className="flex flex-col w-full">
      {/* Hero Section - Clean, Authoritative, High Contrast */}
      <section className="bg-gradient-to-b from-navy-900 via-navy-900 to-navy-950 text-white py-14 md:py-20 border-b border-navy-800">
        <div className="gov-container flex flex-col items-center text-center">
          
          {/* Institutional Trust Badge */}
          <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-navy-800/80 border border-navy-700 text-xs font-semibold text-slate-200 mb-6">
            <span className="w-2 h-2 rounded-full bg-success-400"></span>
            <span>National Government Assistance & Credit Directory</span>
          </div>
          
          <h1 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-heading font-extrabold mb-5 max-w-4xl tracking-tight leading-[1.15] text-white">
            Find Government Schemes and Loans tailored to your profile
          </h1>
          
          <p className="text-base sm:text-lg text-slate-300 mb-8 max-w-2xl leading-relaxed font-normal">
            An independent, rules-based discovery platform helping citizens verify eligibility for central and state welfare programs, scholarships, and subsidized credit.
          </p>
          
          {/* Functional Hero Search Bar */}
          <form 
            onSubmit={handleSearchSubmit} 
            className="w-full max-w-2xl mb-8 flex flex-col sm:flex-row gap-2 bg-white p-2 rounded-lg shadow-md border border-slate-200"
            role="search"
            aria-label="Scheme and loan quick search"
          >
            <div className="relative flex-1 flex items-center">
              <Search className="w-5 h-5 text-slate-400 ml-3 shrink-0" />
              <input
                type="text"
                value={keyword}
                onChange={(e) => setKeyword(e.target.value)}
                placeholder="Search by scheme name or benefit (e.g. Mudra, Kisan, PMAY, Scholarship)..."
                className="w-full h-11 px-3 text-sm text-slate-900 placeholder:text-slate-400 bg-transparent focus:outline-none"
                aria-label="Search term"
              />
            </div>
            <Button type="submit" size="md" className="h-11 px-6 shadow-xs font-semibold">
              Search Directory
            </Button>
          </form>
          
          {/* Action Pathways */}
          <div className="flex flex-wrap items-center justify-center gap-3 w-full max-w-xl mb-10">
            <Button 
              size="md" 
              className="bg-primary-600 hover:bg-primary-500 text-white font-semibold shadow-xs" 
              onClick={() => navigate("/eligibility")}
            >
              <Search className="w-4 h-4 mr-2" /> Check My Eligibility
            </Button>
            <Button 
              variant="outline" 
              size="md" 
              className="bg-white/10 hover:bg-white/20 text-white border-white/20 hover:border-white/40" 
              onClick={() => navigate("/schemes")}
            >
              Browse Schemes
            </Button>
            <Button 
              variant="outline" 
              size="md" 
              className="bg-white/10 hover:bg-white/20 text-white border-white/20 hover:border-white/40" 
              onClick={() => navigate("/loans")}
            >
              Government Loans
            </Button>
          </div>

          {/* Core Trust Indicators Strip */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 w-full max-w-4xl pt-8 border-t border-navy-800 text-left">
            <div className="flex items-start gap-2.5">
              <ShieldCheck className="w-5 h-5 text-success-400 shrink-0 mt-0.5" />
              <div>
                <p className="text-xs font-bold text-white">Direct Official Portals</p>
                <p className="text-[11px] text-slate-400">Zero middleman redirection</p>
              </div>
            </div>
            <div className="flex items-start gap-2.5">
              <CheckCircle2 className="w-5 h-5 text-success-400 shrink-0 mt-0.5" />
              <div>
                <p className="text-xs font-bold text-white">Verified Guidelines</p>
                <p className="text-[11px] text-slate-400">Published gazette criteria</p>
              </div>
            </div>
            <div className="flex items-start gap-2.5">
              <Building2 className="w-5 h-5 text-success-400 shrink-0 mt-0.5" />
              <div>
                <p className="text-xs font-bold text-white">Central & State</p>
                <p className="text-[11px] text-slate-400">Pan-India coverage</p>
              </div>
            </div>
            <div className="flex items-start gap-2.5">
              <Coins className="w-5 h-5 text-success-400 shrink-0 mt-0.5" />
              <div>
                <p className="text-xs font-bold text-white">100% Free Service</p>
                <p className="text-[11px] text-slate-400">No citizen charges</p>
              </div>
            </div>
          </div>

        </div>
      </section>

      {/* Featured Categories Grid */}
      <section className="py-16 md:py-20 bg-slate-50 border-b border-slate-200">
        <div className="gov-container">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <h2 className="text-2xl md:text-3xl font-heading font-extrabold text-slate-900 mb-3 tracking-tight">
              Assistance by Sector & Purpose
            </h2>
            <p className="text-sm text-slate-600 leading-relaxed">
              Explore targeted welfare programs and government-supported credit facilities grouped by primary beneficiary category.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-5">
            {[
              { 
                icon: GraduationCap, 
                title: "Students & Education", 
                desc: "Post-matric scholarships, merit incentives, and subsidized study credit lines.", 
                route: "/schemes",
                tag: "Scholarships"
              },
              { 
                icon: Tractor, 
                title: "Agriculture & Dairy", 
                desc: "PM-Kisan direct income aid, Kisan Credit Cards, and livestock assistance.", 
                route: "/schemes",
                tag: "Farmer Aid"
              },
              { 
                icon: Briefcase, 
                title: "Business & MSME Loans", 
                desc: "Collateral-free Mudra credit, PMEGP subsidies, and Stand-Up India funding.", 
                route: "/loans",
                tag: "Credit Lines"
              },
              { 
                icon: HomeIcon, 
                title: "Housing Assistance", 
                desc: "PMAY interest subventions, construction grants, and urban housing credit.", 
                route: "/schemes",
                tag: "Housing Grants"
              },
              { 
                icon: HeartHandshake, 
                title: "Social Welfare & Seniors", 
                desc: "Old age pensions, PwD aids, and women empowerment initiatives.", 
                route: "/schemes",
                tag: "Welfare"
              }
            ].map((cat, i) => (
              <Card 
                key={i} 
                className="hover:border-primary-400 transition-all cursor-pointer bg-white group flex flex-col"
                onClick={() => navigate(cat.route)}
              >
                <CardHeader className="p-5 pb-3">
                  <div className="w-10 h-10 rounded-md bg-navy-50 flex items-center justify-center text-navy-800 mb-3 group-hover:bg-primary-600 group-hover:text-white transition-colors">
                    <cat.icon className="w-5 h-5" />
                  </div>
                  <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1 block">
                    {cat.tag}
                  </span>
                  <CardTitle className="text-base font-bold text-slate-900 group-hover:text-primary-600 transition-colors">
                    {cat.title}
                  </CardTitle>
                </CardHeader>
                <CardContent className="p-5 pt-0 text-xs text-slate-600 leading-relaxed flex-1 flex flex-col justify-between">
                  <p className="mb-4">{cat.desc}</p>
                  <span className="inline-flex items-center text-xs font-semibold text-primary-600 group-hover:translate-x-1 transition-transform">
                    Explore Programs <ArrowRight className="w-3.5 h-3.5 ml-1" />
                  </span>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>
      
      {/* How the Portal Works - 3 Step Flow */}
      <section className="py-16 bg-white border-b border-slate-200">
        <div className="gov-container">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <Badge variant="default" className="mb-3">Transparent Process</Badge>
            <h2 className="text-2xl md:text-3xl font-heading font-extrabold text-slate-900 mb-3 tracking-tight">
              How GovSchemes Works
            </h2>
            <p className="text-sm text-slate-600">
              Three simple steps to discover, evaluate eligibility, and access direct official applications.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="p-6 rounded-lg border border-slate-200 bg-slate-50/50 flex flex-col">
              <span className="text-3xl font-heading font-extrabold text-primary-600 mb-3">01</span>
              <h3 className="text-base font-bold text-slate-900 mb-2">Provide Basic Criteria</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Complete a short questionnaire detailing your state, age, annual income bracket, and primary assistance objective.
              </p>
            </div>

            <div className="p-6 rounded-lg border border-slate-200 bg-slate-50/50 flex flex-col">
              <span className="text-3xl font-heading font-extrabold text-primary-600 mb-3">02</span>
              <h3 className="text-base font-bold text-slate-900 mb-2">Automated Rules Matching</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Our eligibility engine matches your parameters against codified gazette rules and highlights exact qualifying criteria.
              </p>
            </div>

            <div className="p-6 rounded-lg border border-slate-200 bg-slate-50/50 flex flex-col">
              <span className="text-3xl font-heading font-extrabold text-primary-600 mb-3">03</span>
              <h3 className="text-base font-bold text-slate-900 mb-2">Direct Official Application</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Access verified national and state portal links or bank branch guidelines with complete document checklists.
              </p>
            </div>
          </div>

          {/* Action CTA Banner */}
          <div className="mt-12 p-8 rounded-lg bg-navy-900 text-white flex flex-col sm:flex-row items-center justify-between gap-6 border border-navy-800">
            <div>
              <h3 className="text-xl font-bold mb-1">Check Your Eligibility in 3 Minutes</h3>
              <p className="text-xs text-slate-300 leading-relaxed max-w-xl">
                Get an instant breakdown of schemes where you meet 100% of the criteria, plus required document preparation.
              </p>
            </div>
            <Button 
              size="lg" 
              className="bg-primary-600 hover:bg-primary-500 text-white font-semibold shrink-0 shadow-xs" 
              onClick={() => navigate("/eligibility")}
            >
              Start Eligibility Assessment <ArrowRight className="w-4 h-4 ml-1.5" />
            </Button>
          </div>
        </div>
      </section>

      {/* Public Safety & Non-Affiliation Disclaimer Strip */}
      <section className="py-8 bg-slate-100/70 border-b border-slate-200 text-xs text-slate-600">
        <div className="gov-container flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-start gap-2.5">
            <ShieldCheck className="w-4 h-4 text-slate-500 shrink-0 mt-0.5" />
            <p className="leading-relaxed">
              <strong>Public Transparency Notice:</strong> GovSchemes is an independent informational guide. We do not collect scheme processing fees, grant direct approvals, or disburse funds.
            </p>
          </div>
          <Button 
            variant="ghost" 
            size="sm" 
            className="text-xs font-semibold text-primary-700 hover:text-primary-800 shrink-0 p-0 h-auto"
            onClick={() => navigate("/disclaimer")}
          >
            Read Full Disclaimer →
          </Button>
        </div>
      </section>
    </div>
  );
}

