import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ExternalLink, ShieldCheck, AlertCircle, ArrowRight, Loader2, X } from "lucide-react";
import { Button } from "../ui/Button";
import { trackingService, type ITrackedApplication } from "../../services/trackingService";
import { CitizenAuthModal } from "../auth/CitizenAuthModal";

interface StartTrackingModalProps {
  isOpen: boolean;
  onClose: () => void;
  schemeId: number;
  schemeTitle: string;
  department?: string | null;
  targetPortalUrl?: string | null;
}

export function StartTrackingModal({
  isOpen,
  onClose,
  schemeId,
  schemeTitle,
  department,
  targetPortalUrl,
}: StartTrackingModalProps) {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [createdApp, setCreatedApp] = useState<ITrackedApplication | null>(null);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [userNotes, setUserNotes] = useState("");

  if (!isOpen) return null;

  const handleStart = async () => {
    // Check if citizen is logged in
    if (!trackingService.isAuthenticated()) {
      setShowAuthModal(true);
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // 1. Start or resume tracking record
      const trackRes = await trackingService.startTracking(schemeId, userNotes || undefined);
      const app = trackRes.application;

      // 2. Launch external portal in backend audit
      const launchData = await trackingService.launchPortal(app.id);

      // 3. Open sovereign portal in new tab
      const finalUrl = launchData.target_portal_url || targetPortalUrl || "https://www.myscheme.gov.in";
      window.open(finalUrl, "_blank", "noopener,noreferrer");

      setCreatedApp(app);
    } catch (err: any) {
      setError(err?.response?.data?.detail || "Could not initialize tracking. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-xs p-4">
        <div className="bg-white rounded-2xl shadow-2xl max-w-lg w-full overflow-hidden border border-slate-100 animate-in fade-in zoom-in-95 duration-150">
          <div className="bg-gradient-to-r from-emerald-600 to-teal-700 p-6 text-white relative">
            <button
              onClick={onClose}
              className="absolute top-4 right-4 text-white/80 hover:text-white hover:bg-white/10 p-1.5 rounded-full transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-white/10 flex items-center justify-center border border-white/20">
                <ShieldCheck className="w-6 h-6 text-emerald-200" />
              </div>
              <div>
                <h2 className="text-xl font-bold tracking-tight">Start Application Tracking</h2>
                <p className="text-xs text-emerald-100 mt-0.5">Assisted official portal journey & lifecycle tracking</p>
              </div>
            </div>
          </div>

          <div className="p-6 space-y-4">
            {error && (
              <div className="p-3 text-xs bg-rose-50 text-rose-700 rounded-lg border border-rose-200">
                {error}
              </div>
            )}

            {!createdApp ? (
              <>
                <div className="bg-slate-50 border border-slate-200/80 rounded-xl p-4 space-y-2">
                  <div className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Target Program</div>
                  <div className="text-sm font-bold text-slate-900">{schemeTitle}</div>
                  <div className="text-xs text-slate-600">Administered by: <span className="font-medium text-slate-800">{department || "Government of India"}</span></div>
                  {targetPortalUrl && (
                    <div className="text-xs text-primary-700 truncate font-mono mt-1">
                      Portal: {targetPortalUrl}
                    </div>
                  )}
                </div>

                <div className="bg-amber-50/70 border border-amber-200/60 rounded-xl p-3.5 flex items-start gap-3">
                  <AlertCircle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
                  <p className="text-xs text-amber-900 leading-relaxed">
                    <strong>Official Sovereign Portal Notice:</strong> Clicking continue will create a persistent GovSchemes tracking record and launch the official external government application portal in a new tab. GovSchemes does not submit forms or collect credentials on your behalf without direct authorization.
                  </p>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Personal Application Note (Optional)
                  </label>
                  <input
                    type="text"
                    value={userNotes}
                    onChange={(e) => setUserNotes(e.target.value)}
                    placeholder="e.g. Applying for solar subsidy for residential house"
                    className="w-full px-3 py-2 text-sm border border-slate-200 rounded-lg focus:outline-hidden focus:ring-2 focus:ring-primary-500"
                  />
                </div>

                <div className="pt-2 flex items-center justify-end gap-3">
                  <Button variant="outline" onClick={onClose} className="px-4 py-2 text-xs">
                    Cancel
                  </Button>
                  <Button
                    variant="primary"
                    onClick={handleStart}
                    disabled={loading}
                    className="px-5 py-2 text-xs font-semibold flex items-center gap-2 shadow-md bg-emerald-600 hover:bg-emerald-700 text-white"
                  >
                    {loading ? (
                      <>
                        <Loader2 className="w-4 h-4 animate-spin" /> Initializing...
                      </>
                    ) : (
                      <>
                        Launch Official Portal & Track <ExternalLink className="w-4 h-4 ml-1" />
                      </>
                    )}
                  </Button>
                </div>
              </>
            ) : (
              <div className="space-y-4 text-center py-2">
                <div className="w-12 h-12 bg-emerald-100 text-emerald-600 rounded-full flex items-center justify-center mx-auto">
                  <ShieldCheck className="w-7 h-7" />
                </div>
                <div>
                  <h3 className="font-bold text-slate-900 text-base">Tracking Record Initialized!</h3>
                  <p className="text-xs text-slate-600 mt-1 max-w-sm mx-auto">
                    The official application portal was opened in a new tab. After completing your application, return here to save your Application Reference Number and receive updates.
                  </p>
                </div>

                <div className="bg-slate-50 p-3 rounded-lg border border-slate-200 text-left text-xs space-y-1">
                  <div><strong>Application ID:</strong> #{createdApp.id}</div>
                  <div><strong>Status:</strong> <span className="text-emerald-700 font-semibold">{createdApp.status}</span></div>
                  <div><strong>Verification Level:</strong> {createdApp.verification_level}</div>
                </div>

                <div className="pt-2 flex justify-center gap-3">
                  <Button
                    variant="primary"
                    onClick={() => {
                      onClose();
                      navigate(`/applications/${createdApp.id}`);
                    }}
                    className="px-5 py-2 text-xs font-semibold flex items-center gap-2"
                  >
                    Go to Application Tracker <ArrowRight className="w-4 h-4" />
                  </Button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      <CitizenAuthModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onSuccess={() => {
          setShowAuthModal(false);
          handleStart();
        }}
      />
    </>
  );
}

