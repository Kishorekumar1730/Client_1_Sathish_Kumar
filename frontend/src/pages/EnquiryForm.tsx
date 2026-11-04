import { useState } from "react";
import { useParams, Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { enquirySchema, type EnquiryFormData } from "../schemas/forms";
import { Card, CardHeader, CardTitle, CardContent } from "../components/ui/Card";
import { Input } from "../components/ui/Input";
import { Label } from "../components/ui/LabelAndSelect";
import { Button } from "../components/ui/Button";
import { Badge } from "../components/ui/Badge";
import { Alert } from "../components/ui/Alert";
import { ArrowLeft, CheckCircle2 } from "lucide-react";
import { schemesService } from "../services/schemesService";
import type { ApiError } from "../services/apiClient";

export function EnquiryForm() {
  const { id } = useParams<{ id: string }>();
  const [isSuccess, setIsSuccess] = useState(false);
  const [globalError, setGlobalError] = useState<ApiError | null>(null);
  const navigate = useNavigate();

  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<EnquiryFormData>({
    resolver: zodResolver(enquirySchema),
    defaultValues: {
      schemeId: id || "",
    }
  });

  const onSubmit = async (data: EnquiryFormData) => {
    try {
      setGlobalError(null);
      await schemesService.submitEnquiry(data);
      setIsSuccess(true);
    } catch (err: any) {
      setGlobalError(err);
    }
  };

  if (isSuccess) {
    return (
      <div className="gov-container py-16 max-w-lg text-center">
        <div className="w-14 h-14 bg-emerald-50 text-emerald-600 rounded-full flex items-center justify-center mx-auto mb-4 border border-emerald-200">
          <CheckCircle2 className="w-7 h-7" />
        </div>
        <h1 className="text-2xl font-heading font-bold text-slate-900 mb-2">Guidance Request Received</h1>
        <p className="text-slate-600 mb-6 text-sm leading-relaxed">
          Your informational enquiry has been logged. Our citizen assistance team will provide procedural guidance on navigating the official government department or partner bank counters.
        </p>
        <div className="p-3 bg-slate-50 rounded border border-slate-200 text-xs text-slate-500 mb-6 text-left">
          <strong>Important Reminder:</strong> This does not constitute an official government scheme sanction or loan approval. Official verification occurs exclusively through the competent authority.
        </div>
        <Button className="w-full h-10" onClick={() => navigate("/")}>
          Return to Home
        </Button>
      </div>
    );
  }

  return (
    <div className="gov-container py-10 max-w-2xl">
      <Link to="/schemes" className="inline-flex items-center text-sm font-medium text-slate-600 hover:text-primary-600 mb-6 transition-colors">
        <ArrowLeft className="w-4 h-4 mr-1.5" /> Back to Directory
      </Link>

      <div className="mb-6">
        <h1 className="text-2xl md:text-3xl font-heading font-bold text-slate-900 mb-2">Submit Citizen Guidance Enquiry</h1>
        <p className="text-sm text-slate-600 leading-relaxed">
          If online application is unavailable or you need assistance locating your district office or bank branch, submit an enquiry below.
        </p>
      </div>

      <div className="p-3.5 bg-primary-50/60 border border-primary-200/80 rounded-[var(--radius-card)] text-xs text-primary-950 mb-6 space-y-1">
        <p className="font-bold">Public Notice & Advisory:</p>
        <p className="text-slate-600 leading-relaxed">
          GovSchemes is an independent public information platform. We do not charge fees, collect deposits, or directly disburse government subsidies or loans.
        </p>
      </div>

      <Card className="bg-white border-slate-200 shadow-sm">
        <CardHeader className="bg-slate-50 border-b border-slate-100 p-6 rounded-t-[var(--radius-card)]">
          <div className="flex items-center justify-between mb-2">
            <Badge variant="info">Citizen Guidance</Badge>
            <span className="text-xs text-slate-500 font-mono">Ref ID: {id?.slice(0, 8)}</span>
          </div>
          <CardTitle className="text-lg font-heading font-bold text-slate-900">Program Guidance Request</CardTitle>
          <p className="text-xs text-slate-500 mt-1">Please provide accurate contact details so we can direct you to the correct official center.</p>
        </CardHeader>
        <CardContent className="p-6 md:p-8">
          {globalError && (
            <Alert type="error" title="Submission Failed" message={globalError.message} className="mb-6" />
          )}
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
            <input type="hidden" {...register("schemeId")} />

            <div className="space-y-1.5">
              <Label htmlFor="fullName">Full Name <span className="text-error-500">*</span></Label>
              <Input id="fullName" placeholder="e.g. Ramesh Kumar" {...register("fullName")} error={errors.fullName?.message} />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <Label htmlFor="phone">Mobile Phone Number <span className="text-error-500">*</span></Label>
                <Input id="phone" placeholder="10-digit mobile number" {...register("phone")} error={errors.phone?.message} />
              </div>
              
              <div className="space-y-1.5">
                <Label htmlFor="email">Email Address (Optional)</Label>
                <Input id="email" type="email" placeholder="name@example.com" {...register("email")} error={errors.email?.message} />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <Label htmlFor="location">District / City <span className="text-error-500">*</span></Label>
                <Input id="location" placeholder="e.g. Chennai / Coimbatore" {...register("location")} error={errors.location?.message} />
              </div>
              
              <div className="space-y-1.5">
                <Label htmlFor="requestedAmount">Target Assistance / Loan Amount (₹, Optional)</Label>
                <Input id="requestedAmount" type="number" placeholder="e.g. 50000" {...register("requestedAmount", { valueAsNumber: true, setValueAs: v => v === "" ? null : parseInt(v, 10) })} error={errors.requestedAmount?.message} />
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="additionalNotes">Specific Query or Assistance Needed</Label>
              <textarea 
                id="additionalNotes" 
                rows={3}
                className="w-full rounded-[var(--radius-card)] border border-slate-300 bg-white p-3 text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500 transition-colors" 
                placeholder="Mention whether you need document assistance, bank branch contacts, or offline office location..."
                {...register("additionalNotes")} 
              />
            </div>

            <div className="pt-2 border-t border-slate-100">
              <Button type="submit" className="w-full h-10 font-semibold text-sm" isLoading={isSubmitting}>
                Submit Guidance Request
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
