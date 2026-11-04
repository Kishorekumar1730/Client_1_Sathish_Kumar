import { Link } from "react-router-dom";
import { Button } from "../components/ui/Button";
import { ArrowLeft, FileQuestion } from "lucide-react";

export function NotFound() {
  return (
    <div className="gov-container py-24 max-w-2xl text-center">
      <div className="w-16 h-16 bg-slate-100 rounded-full border border-slate-200 flex items-center justify-center mx-auto mb-6 text-slate-400">
        <FileQuestion className="w-8 h-8" />
      </div>
      <h1 className="text-3xl md:text-4xl font-heading font-bold text-slate-900 mb-3 tracking-tight">404 - Page Not Found</h1>
      <p className="text-base text-slate-600 mb-8 max-w-md mx-auto leading-relaxed">
        The page you are looking for does not exist or has been moved. Explore our directory of government schemes and loans.
      </p>
      <div className="flex flex-col sm:flex-row gap-3 justify-center">
        <Link to="/">
          <Button variant="primary" className="h-10 px-5">
            <ArrowLeft className="w-4 h-4 mr-2" /> Return to Home
          </Button>
        </Link>
        <Link to="/schemes">
          <Button variant="outline" className="h-10 px-5">
            Browse All Schemes
          </Button>
        </Link>
      </div>
    </div>
  );
}
