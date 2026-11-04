import { useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Card, CardHeader, CardTitle, CardContent } from "../components/ui/Card";
import { Input } from "../components/ui/Input";
import { Button } from "../components/ui/Button";
import { Alert } from "../components/ui/Alert";
import { Shield, Loader2 } from "lucide-react";
import { authService } from "../services/authService";
import { loginSchema, type LoginFormData } from "../schemas/forms";
import type { ApiError } from "../services/apiClient";

export function AdminLogin() {
  const navigate = useNavigate();
  const location = useLocation();
  const [globalError, setGlobalError] = useState<ApiError | null>(null);

  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema)
  });

  // Where to send the user after login
  const from = location.state?.from?.pathname || "/admin";

  const onSubmit = async (data: LoginFormData) => {
    try {
      setGlobalError(null);
      await authService.login(data);
      navigate(from, { replace: true });
    } catch (err: any) {
      setGlobalError(err);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
      <Card className="w-full max-w-md shadow-sm border border-slate-200 border-t-2 border-t-primary-600 bg-white">
        <CardHeader className="text-center pb-2 pt-8">
          <div className="mx-auto bg-primary-50 w-12 h-12 rounded flex items-center justify-center mb-3 border border-primary-200">
            <Shield className="w-6 h-6 text-primary-700" />
          </div>
          <CardTitle className="text-2xl font-heading font-bold text-slate-900">Admin Portal Sign In</CardTitle>
          <p className="text-xs text-slate-500 mt-1">Authorized personnel access for scheme and link verification</p>
        </CardHeader>
        <CardContent className="p-6 md:p-8">
          {globalError && (
            <Alert type="error" message={globalError.message} className="mb-6" />
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-700 uppercase tracking-wider block">Email Address</label>
              <Input
                type="email"
                placeholder="admin@govschemes.local"
                {...register("email")}
                error={errors.email?.message}
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-700 uppercase tracking-wider block">Password</label>
              <Input
                type="password"
                placeholder="••••••••"
                {...register("password")}
                error={errors.password?.message}
              />
            </div>

            <div className="pt-2">
              <Button type="submit" className="w-full h-10 font-semibold text-sm" disabled={isSubmitting}>
                {isSubmitting ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" /> Authenticating...
                  </>
                ) : (
                  "Secure Sign In"
                )}
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
