import { useState, useEffect } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { Menu, X, Landmark, ShieldCheck, User, LogOut } from "lucide-react";
import { Button } from "../components/ui/Button";
import { CitizenAuthModal } from "../components/auth/CitizenAuthModal";
import { trackingService, type ICitizenUser } from "../services/trackingService";

export function Header() {
  const navigate = useNavigate();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [currentUser, setCurrentUser] = useState<ICitizenUser | null>(null);

  useEffect(() => {
    // Check initial user
    setCurrentUser(trackingService.getUser());
  }, []);

  const handleLogout = () => {
    trackingService.logout();
    setCurrentUser(null);
    navigate("/");
  };

  const getNavLinkClass = ({ isActive }: { isActive: boolean }) =>
    `text-sm font-medium transition-colors relative py-5 ${
      isActive 
        ? "text-primary-700 font-bold border-b-2 border-primary-600" 
        : "text-slate-600 hover:text-primary-600"
    }`;

  const getMobileNavLinkClass = ({ isActive }: { isActive: boolean }) =>
    `block text-sm font-medium transition-colors rounded-md ${
      isActive 
        ? "text-primary-700 font-bold bg-primary-50 px-3 py-2 border-l-4 border-primary-600" 
        : "text-slate-700 hover:text-primary-600 px-3 py-2 hover:bg-slate-50"
    }`;

  return (
    <>
      <header className="sticky top-0 z-50 w-full bg-white border-b border-slate-200 shadow-2xs">
        {/* Top Government Trust Banner */}
        <div className="bg-navy-900 text-slate-200 text-xs py-1.5 px-4 hidden sm:block">
          <div className="gov-container flex items-center justify-between text-[11px] font-medium tracking-wide">
            <div className="flex items-center gap-2">
              <span className="inline-block w-2 h-2 rounded-full bg-success-500"></span>
              <span>National Schemes & Credit Discovery Platform</span>
              <span className="text-slate-400">|</span>
              <span className="text-slate-300">Central & State Government Assistance</span>
            </div>
            <div className="flex items-center gap-3 text-slate-300">
              <span className="flex items-center gap-1">
                <ShieldCheck className="w-3.5 h-3.5 text-success-400" />
                Direct Official Portals
              </span>
              <span>•</span>
              <span>Free Public Service</span>
            </div>
          </div>
        </div>

        {/* Main Navigation Bar */}
        <div className="gov-container h-16 flex items-center justify-between">
          {/* Brand Logo */}
          <Link 
            to="/" 
            className="flex items-center gap-3 text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-600 rounded-md group"
            aria-label="GovSchemes Home"
          >
            <div className="bg-navy-900 text-white p-2 rounded-md shadow-2xs group-hover:bg-primary-700 transition-colors">
              <Landmark className="h-5 w-5" />
            </div>
            <div className="flex flex-col">
              <span className="font-heading font-extrabold text-xl tracking-tight text-slate-900 leading-tight">
                GovSchemes
              </span>
              <span className="text-[10px] uppercase tracking-wider text-slate-500 font-semibold leading-none">
                Government Schemes & Loans
              </span>
            </div>
          </Link>

          {/* Desktop Nav */}
          <nav className="hidden md:flex items-center gap-7 h-full" aria-label="Main Navigation">
            <NavLink to="/schemes" className={getNavLinkClass}>
              Browse Schemes
            </NavLink>
            <NavLink to="/loans" className={getNavLinkClass}>
              Government Loans
            </NavLink>
            <NavLink to="/eligibility" className={getNavLinkClass}>
              Check Eligibility
            </NavLink>
            <NavLink to="/applications" className={getNavLinkClass}>
              My Applications
            </NavLink>
          </nav>

          {/* Desktop Actions */}
          <div className="hidden md:flex items-center gap-3">
            {currentUser ? (
              <div className="flex items-center gap-2">
                <Link
                  to="/applications"
                  className="flex items-center gap-1.5 text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 px-3 py-1.5 rounded-lg border border-slate-200 transition-colors"
                >
                  <User className="w-3.5 h-3.5 text-emerald-600" />
                  <span>{currentUser.full_name?.split(" ")[0] || "Citizen"}</span>
                </Link>
                <button
                  onClick={handleLogout}
                  className="p-1.5 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded transition-colors"
                  title="Sign Out"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setShowAuthModal(true)}
                className="text-slate-700 font-medium hover:text-emerald-700"
              >
                Sign In
              </Button>
            )}

            <Link to="/admin/login">
              <Button variant="ghost" size="sm" className="text-slate-500">Admin</Button>
            </Link>
            <Link to="/eligibility">
              <Button variant="primary" size="sm">Find My Scheme</Button>
            </Link>
          </div>

          {/* Mobile Menu Toggle */}
          <button 
            className="md:hidden p-2 text-slate-700 hover:text-slate-900 hover:bg-slate-100 rounded-md"
            onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
            aria-label="Toggle Menu"
            aria-expanded={isMobileMenuOpen}
          >
            {isMobileMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
          </button>
        </div>

        {/* Mobile Nav */}
        {isMobileMenuOpen && (
          <div className="md:hidden border-t border-slate-200 bg-white px-4 py-3 space-y-1 shadow-md">
            <NavLink to="/schemes" className={getMobileNavLinkClass} onClick={() => setIsMobileMenuOpen(false)}>
              Browse Schemes
            </NavLink>
            <NavLink to="/loans" className={getMobileNavLinkClass} onClick={() => setIsMobileMenuOpen(false)}>
              Government Loans
            </NavLink>
            <NavLink to="/eligibility" className={getMobileNavLinkClass} onClick={() => setIsMobileMenuOpen(false)}>
              Check Eligibility
            </NavLink>
            <NavLink to="/applications" className={getMobileNavLinkClass} onClick={() => setIsMobileMenuOpen(false)}>
              My Applications
            </NavLink>

            <div className="pt-3 mt-2 border-t border-slate-100 flex flex-col gap-2">
              {currentUser ? (
                <div className="flex items-center justify-between p-2 bg-slate-50 rounded-lg border border-slate-200">
                  <span className="text-xs font-semibold text-slate-700">Signed in as {currentUser.full_name}</span>
                  <button
                    onClick={() => {
                      handleLogout();
                      setIsMobileMenuOpen(false);
                    }}
                    className="text-xs text-rose-600 font-semibold"
                  >
                    Logout
                  </button>
                </div>
              ) : (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setIsMobileMenuOpen(false);
                    setShowAuthModal(true);
                  }}
                  className="w-full justify-center"
                >
                  Citizen Sign In
                </Button>
              )}
              <Link to="/admin/login" onClick={() => setIsMobileMenuOpen(false)}>
                <Button variant="ghost" size="sm" className="w-full justify-center text-slate-500">Admin Portal</Button>
              </Link>
              <Link to="/eligibility" onClick={() => setIsMobileMenuOpen(false)}>
                <Button variant="primary" size="sm" className="w-full justify-center">Find My Scheme</Button>
              </Link>
            </div>
          </div>
        )}
      </header>

      {/* Citizen Authentication Modal */}
      <CitizenAuthModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onSuccess={() => {
          setCurrentUser(trackingService.getUser());
          setShowAuthModal(false);
        }}
      />
    </>
  );
}
