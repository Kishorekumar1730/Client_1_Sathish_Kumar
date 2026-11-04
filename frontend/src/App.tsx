import { Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { MainLayout } from './layouts/MainLayout';
import { ProtectedRoute } from './components/auth/ProtectedRoute';
import { ErrorBoundary } from './components/ui/ErrorBoundary';
import { ScrollToTop } from './components/ScrollToTop';
import { Loader2 } from 'lucide-react';

// Lazy load pages for code splitting
const Home = lazy(() => import('./pages/Home').then(module => ({ default: module.Home })));
const EligibilityCheck = lazy(() => import('./pages/EligibilityCheck').then(module => ({ default: module.EligibilityCheck })));
const Recommendations = lazy(() => import('./pages/Recommendations').then(module => ({ default: module.Recommendations })));
const BrowseSchemes = lazy(() => import('./pages/BrowseSchemes').then(module => ({ default: module.BrowseSchemes })));
const GovernmentLoans = lazy(() => import('./pages/GovernmentLoans').then(module => ({ default: module.GovernmentLoans })));
const SchemeDetails = lazy(() => import('./pages/SchemeDetails').then(module => ({ default: module.SchemeDetails })));
const ApplicationTrackingDashboard = lazy(() => import('./pages/ApplicationTrackingDashboard').then(module => ({ default: module.ApplicationTrackingDashboard })));
const ApplicationDetails = lazy(() => import('./pages/ApplicationDetails').then(module => ({ default: module.ApplicationDetails })));
const EnquiryForm = lazy(() => import('./pages/EnquiryForm').then(module => ({ default: module.EnquiryForm })));
const AdminLogin = lazy(() => import('./pages/AdminLogin').then(module => ({ default: module.AdminLogin })));
const AdminDashboard = lazy(() => import('./pages/AdminDashboard').then(module => ({ default: module.AdminDashboard })));
const PrivacyPolicy = lazy(() => import('./pages/PrivacyPolicy').then(module => ({ default: module.PrivacyPolicy })));
const TermsOfService = lazy(() => import('./pages/TermsOfService').then(module => ({ default: module.TermsOfService })));
const Disclaimer = lazy(() => import('./pages/Disclaimer').then(module => ({ default: module.Disclaimer })));
const NotFound = lazy(() => import('./pages/NotFound').then(module => ({ default: module.NotFound })));

const PageLoader = () => (
  <div className="flex items-center justify-center min-h-[50vh]">
    <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
  </div>
);

function App() {
  return (
    <ErrorBoundary>
      <BrowserRouter>
        <ScrollToTop />
        <Suspense fallback={<PageLoader />}>
          <Routes>
            <Route path="/" element={<MainLayout />}>
              <Route index element={<Home />} />
              <Route path="eligibility" element={<EligibilityCheck />} />
              <Route path="recommendations" element={<Recommendations />} />
              <Route path="schemes" element={<BrowseSchemes />} />
              <Route path="loans" element={<GovernmentLoans />} />
              <Route path="applications" element={<ApplicationTrackingDashboard />} />
              <Route path="applications/:id" element={<ApplicationDetails />} />
              <Route path="schemes/:id" element={<SchemeDetails />} />
              <Route path="loans/:id" element={<SchemeDetails />} />
              <Route path="scheme/:id" element={<SchemeDetails />} />
              <Route path="loan/:id" element={<SchemeDetails />} />
              <Route path="enquiry/:id" element={<EnquiryForm />} />
              <Route path="privacy" element={<PrivacyPolicy />} />
              <Route path="terms" element={<TermsOfService />} />
              <Route path="disclaimer" element={<Disclaimer />} />
              <Route path="*" element={<NotFound />} />
            </Route>
            
            {/* Admin Routes */}
            <Route path="/admin/login" element={<AdminLogin />} />
            <Route 
              path="/admin/*" 
              element={
                <ProtectedRoute>
                  <AdminDashboard />
                </ProtectedRoute>
              } 
            />
          </Routes>
        </Suspense>
      </BrowserRouter>
    </ErrorBoundary>
  );
}

export default App;
