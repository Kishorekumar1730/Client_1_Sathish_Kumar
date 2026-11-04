import { useNavigate } from "react-router-dom";
import { useState, useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { adaptiveEligibilitySchema, type AdaptiveEligibilityFormData } from "../schemas/forms";
import { Card, CardHeader, CardTitle, CardContent } from "../components/ui/Card";
import { Input } from "../components/ui/Input";
import { Label, Select } from "../components/ui/LabelAndSelect";
import { Button } from "../components/ui/Button";
import { Badge } from "../components/ui/Badge";
import { Alert } from "../components/ui/Alert";
import { 
  CheckCircle2, 
  ArrowRight, 
  ArrowLeft, 
  ShieldCheck, 
  GraduationCap, 
  Tractor, 
  Briefcase, 
  User, 
  HeartHandshake, 
  Home, 
  Coins, 
  Sparkles, 
  Lock, 
  Edit3, 
  Info,
  HelpCircle,
  Building,
  Check
} from "lucide-react";

// India States and UTs list for clean, accessible selection
const INDIAN_STATES = [
  "All India / Central",
  "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", 
  "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", 
  "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", 
  "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", 
  "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", 
  "Uttar Pradesh", "Uttarakhand", "West Bengal",
  "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu", 
  "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"
];

// Step 2 Persona options
interface PersonaOption {
  id: string;
  title: string;
  description: string;
  icon: any;
}

const PERSONA_OPTIONS: PersonaOption[] = [
  { id: "Student", title: "Student", description: "School, college, diploma, or university student seeking scholarships or study loans", icon: GraduationCap },
  { id: "Farmer", title: "Farmer / Agriculture", description: "Landholders, tenant cultivators, and dairy / livestock producers", icon: Tractor },
  { id: "Entrepreneur / MSME", title: "Entrepreneur / Business Owner", description: "Small business, startup, shopkeeper, or commercial enterprise", icon: Briefcase },
  { id: "Self-Employed / Artisan", title: "Self-Employed / Artisan", description: "Independent craftsperson, skilled worker, street vendor, or tradesperson", icon: Building },
  { id: "Woman Seeking Assistance", title: "Woman Seeking Assistance", description: "Women-focused empowerment, enterprise, education, and welfare schemes", icon: HeartHandshake },
  { id: "Person with a Disability", title: "Person with a Disability (PwD)", description: "Accessible self-employment, education, and assistive government provisions", icon: User },
  { id: "Senior Citizen", title: "Senior Citizen (60+ yrs)", description: "Pensions, healthcare welfare, and elder care financial assistance", icon: ShieldCheck },
  { id: "Job Seeker / Unemployed", title: "Job Seeker / Unemployed", description: "Skill development, vocational training stipends, and self-employment aid", icon: Sparkles },
  { id: "Housing Seeker", title: "Housing Assistance Seeker", description: "Affordable home allotment, urban / rural house construction subsidies", icon: Home },
  { id: "Loan Seeker", title: "Seeking a Government Loan", description: "Subsidized interest credit, Mudra, or collateral-free guarantees", icon: Coins },
  { id: "Subsidy / Grant Seeker", title: "Seeking Subsidy or Grant", description: "Direct benefit transfers, farm machinery aid, or non-repayable grants", icon: HelpCircle },
];

// Step 5 Assistance Goals options
const ASSISTANCE_GOALS_LIST = [
  "Scholarship / Education Fee Assistance",
  "Direct Financial Grant or Subsidy",
  "Low-Interest Government Loan",
  "Collateral-Free Credit Guarantee",
  "Housing Subsidy or Construction Aid",
  "Farm Equipment or Livestock Subsidy",
  "Skill Development & Apprenticeship Stipend",
  "Monthly Social Security Pension"
];

export function EligibilityCheck() {
  const navigate = useNavigate();
  const [currentStep, setCurrentStep] = useState<number>(1);
  const totalSteps = 6;

  useEffect(() => {
    document.title = `Step ${currentStep} of ${totalSteps} — Inclusive Eligibility Assessment | GovSchemes`;
  }, [currentStep]);

  const { register, handleSubmit, watch, setValue, formState: { errors, isSubmitting } } = useForm<AdaptiveEligibilityFormData>({
    resolver: zodResolver(adaptiveEligibilitySchema),
    defaultValues: {
      fullName: "Applicant",
      age: 25,
      gender: "Male",
      state: "Tamil Nadu",
      district: "Chennai",
      annualIncome: 180000,
      socialCategory: "General",
      occupation: "Citizen",
      residenceArea: "Urban",
      categories: ["Student"],
      educationLevel: "Undergraduate (Degree)",
      farmerDetails: { landholdingCategory: "Marginal (< 1 hectare / 2.5 acres)", activity: ["Crop Farming"] },
      businessDetails: { stage: "New Proposed Business", sector: "Services" },
      disabilityDetails: { isApplicable: false },
      housingDetails: { ownsPuccaHouse: false },
      assistanceGoals: ["Scholarship / Education Fee Assistance"]
    }
  });

  const selectedCategories = watch("categories") || [];
  const selectedGoals = watch("assistanceGoals") || [];
  const selectedState = watch("state");
  const annualIncomeVal = watch("annualIncome");
  const ageVal = watch("age");

  // Category toggle handler
  const toggleCategory = (catId: string) => {
    const current = [...selectedCategories];
    const idx = current.indexOf(catId);
    if (idx >= 0) {
      current.splice(idx, 1);
    } else {
      current.push(catId);
    }
    setValue("categories", current, { shouldValidate: true });
  };

  // Goal toggle handler
  const toggleGoal = (goal: string) => {
    const current = [...selectedGoals];
    const idx = current.indexOf(goal);
    if (idx >= 0) {
      current.splice(idx, 1);
    } else {
      current.push(goal);
    }
    setValue("assistanceGoals", current, { shouldValidate: true });
  };

  const handleNext = () => {
    if (currentStep < totalSteps) {
      setCurrentStep(prev => prev + 1);
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  };

  const handleBack = () => {
    if (currentStep > 1) {
      setCurrentStep(prev => prev - 1);
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  };

  const onSubmit = async (data: AdaptiveEligibilityFormData) => {
    // Map selected categories to primary occupation string for backwards compatibility
    const primaryOccupation = data.categories.length > 0 ? data.categories[0] : (data.occupation || "Citizen");
    const payload = {
      ...data,
      occupation: primaryOccupation
    };
    
    // Smooth transition to recommendations with rich profile state
    navigate("/recommendations", { state: { profile: payload } });
  };

  const hasStudentCategory = selectedCategories.includes("Student");
  const hasFarmerCategory = selectedCategories.includes("Farmer");
  const hasBusinessCategory = selectedCategories.includes("Entrepreneur / MSME") || selectedCategories.includes("Self-Employed / Artisan");
  const hasDisabilityCategory = selectedCategories.includes("Person with a Disability");
  const hasWomanCategory = selectedCategories.includes("Woman Seeking Assistance");
  const hasHousingCategory = selectedCategories.includes("Housing Seeker");
  const hasLoanGoal = selectedGoals.some(g => g.toLowerCase().includes("loan") || g.toLowerCase().includes("credit")) || selectedCategories.includes("Loan Seeker");

  return (
    <div className="gov-container py-10 max-w-4xl" role="main">
      
      {/* Top Breadcrumb & Step Progress Bar */}
      <div className="mb-8">
        <div className="flex items-center justify-between text-xs md:text-sm font-semibold text-slate-500 mb-3" aria-live="polite">
          <span>STEP {currentStep} OF {totalSteps}</span>
          <span className="text-primary-600 font-bold">
            {currentStep === 1 && "Welcome & Overview"}
            {currentStep === 2 && "Identify Your Profile & Needs"}
            {currentStep === 3 && "Core Demographic Parameters"}
            {currentStep === 4 && "Adaptive Specific Questions"}
            {currentStep === 5 && "Assistance Preferences"}
            {currentStep === 6 && "Review & Evidence Match"}
          </span>
        </div>
        
        {/* Accessible Progress Bar */}
        <div 
          className="w-full bg-slate-200 h-2 rounded-full overflow-hidden" 
          role="progressbar" 
          aria-valuenow={(currentStep / totalSteps) * 100} 
          aria-valuemin={0} 
          aria-valuemax={100}
          aria-label={`Assessment progress: Step ${currentStep} of ${totalSteps}`}
        >
          <div 
            className="bg-primary-600 h-full transition-all duration-300 ease-out rounded-full" 
            style={{ width: `${(currentStep / totalSteps) * 100}%` }}
          />
        </div>
      </div>

      <Card className="bg-white border-slate-200 shadow-sm">
        <form onSubmit={handleSubmit(onSubmit)}>

          {/* ============================================================== */}
          {/* STEP 1: WELCOME & PURPOSE                                      */}
          {/* ============================================================== */}
          {currentStep === 1 && (
            <div>
              <CardHeader className="bg-slate-50/80 border-b border-slate-100 p-6 md:p-8 rounded-t-[var(--radius-card)]">
                <div className="inline-flex items-center gap-2 px-2.5 py-1 bg-primary-50 text-primary-800 rounded text-xs font-bold mb-3 w-fit border border-primary-200">
                  <Sparkles className="w-3.5 h-3.5 text-primary-600" />
                  Inclusive Government Scheme Discovery
                </div>
                <CardTitle className="text-2xl md:text-3xl font-heading font-bold text-slate-900 tracking-tight">
                  Find Government Schemes for Your Needs
                </CardTitle>
                <p className="text-base text-slate-600 mt-2 leading-relaxed">
                  Answer a few questions about your circumstances to discover government schemes, scholarships, subsidies, loans, and other financial programs relevant to you.
                </p>
              </CardHeader>

              <CardContent className="p-6 md:p-8 space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="p-4 rounded-[var(--radius-card)] bg-slate-50 border border-slate-200 space-y-2">
                    <div className="w-9 h-9 rounded bg-emerald-100 text-emerald-800 flex items-center justify-center font-bold">
                      <Lock className="w-5 h-5 text-emerald-700" />
                    </div>
                    <h3 className="font-bold text-slate-900 text-sm">Privacy & Data Minimization</h3>
                    <p className="text-xs text-slate-600 leading-normal">
                      We never ask for your Aadhaar, bank credentials, passwords, or sensitive documents.
                    </p>
                  </div>

                  <div className="p-4 rounded-[var(--radius-card)] bg-slate-50 border border-slate-200 space-y-2">
                    <div className="w-9 h-9 rounded bg-primary-100 text-primary-800 flex items-center justify-center font-bold">
                      <ShieldCheck className="w-5 h-5 text-primary-700" />
                    </div>
                    <h3 className="font-bold text-slate-900 text-sm">Evidence-Backed Rules</h3>
                    <p className="text-xs text-slate-600 leading-normal">
                      Matches are determined strictly against verified rules from official gazettes and portals.
                    </p>
                  </div>

                  <div className="p-4 rounded-[var(--radius-card)] bg-slate-50 border border-slate-200 space-y-2">
                    <div className="w-9 h-9 rounded bg-amber-100 text-amber-800 flex items-center justify-center font-bold">
                      <Info className="w-5 h-5 text-amber-700" />
                    </div>
                    <h3 className="font-bold text-slate-900 text-sm">Indicative Discovery</h3>
                    <p className="text-xs text-slate-600 leading-normal">
                      Results provide indicative matching guidance. Official sanction is granted solely by departments or banks.
                    </p>
                  </div>
                </div>

                <div className="p-4 rounded-[var(--radius-card)] bg-slate-50 border border-slate-200 text-xs text-slate-700 space-y-1">
                  <span className="font-bold text-slate-800">What to expect:</span>
                  <ul className="list-disc pl-4 space-y-1">
                    <li>Takes about 2 minutes to complete.</li>
                    <li>Questions adapt dynamically to your selected interests (e.g. Students see course questions, Farmers see crop/land questions).</li>
                    <li>You can review and edit all your answers before seeing personalized recommendations.</li>
                  </ul>
                </div>

                <div className="pt-4 flex items-center justify-end">
                  <Button 
                    type="button" 
                    size="lg" 
                    onClick={handleNext} 
                    className="w-full md:w-auto px-8 shadow-sm flex items-center justify-center gap-2"
                  >
                    Start Eligibility Assessment <ArrowRight className="w-4 h-4" />
                  </Button>
                </div>
              </CardContent>
            </div>
          )}

          {/* ============================================================== */}
          {/* STEP 2: IDENTIFY USER'S NEEDS (MULTI-SELECT PERSONAS)          */}
          {/* ============================================================== */}
          {currentStep === 2 && (
            <div>
              <CardHeader className="bg-slate-50/70 border-b border-slate-100 p-6 md:p-8 rounded-t-[var(--radius-card)]">
                <CardTitle className="text-2xl font-heading font-bold text-slate-900">
                  Step 2: Which categories describe your profile or goals?
                </CardTitle>
                <p className="text-sm text-slate-600 mt-1">
                  Select one or more options that fit your situation. (For example, a user may be a student with a disability, or a woman entrepreneur).
                </p>
              </CardHeader>

              <CardContent className="p-6 md:p-8 space-y-6">
                <div 
                  className="grid grid-cols-1 md:grid-cols-2 gap-3" 
                  role="group" 
                  aria-label="Profile and category selection"
                >
                  {PERSONA_OPTIONS.map((item) => {
                    const isSelected = selectedCategories.includes(item.id);
                    const IconComponent = item.icon;
                    return (
                      <button
                        key={item.id}
                        type="button"
                        onClick={() => toggleCategory(item.id)}
                        aria-pressed={isSelected}
                        className={`text-left p-4 rounded-[var(--radius-card)] border transition-all flex items-start gap-3.5 ${
                          isSelected
                            ? "bg-primary-50/70 border-primary-600 ring-2 ring-primary-500/20 shadow-xs"
                            : "bg-white border-slate-200 hover:border-slate-300 hover:bg-slate-50/50"
                        }`}
                      >
                        <div className={`p-2 rounded shrink-0 mt-0.5 ${isSelected ? "bg-primary-600 text-white" : "bg-slate-100 text-slate-600"}`}>
                          <IconComponent className="w-5 h-5" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center justify-between">
                            <span className="font-bold text-sm text-slate-900">{item.title}</span>
                            {isSelected && <Check className="w-4 h-4 text-primary-600 shrink-0 ml-1" />}
                          </div>
                          <p className="text-xs text-slate-500 mt-1 leading-snug line-clamp-2">
                            {item.description}
                          </p>
                        </div>
                      </button>
                    );
                  })}
                </div>

                {selectedCategories.length === 0 && (
                  <Alert 
                    type="info" 
                    title="Please pick at least one category" 
                    message="Selecting your profile categories enables the system to tailor specific questions in the next steps." 
                  />
                )}

                <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
                  <Button type="button" variant="outline" onClick={handleBack} className="flex items-center gap-1.5">
                    <ArrowLeft className="w-4 h-4" /> Back
                  </Button>
                  <Button 
                    type="button" 
                    onClick={handleNext} 
                    disabled={selectedCategories.length === 0}
                    className="flex items-center gap-1.5 px-6"
                  >
                    Next: Basic Information <ArrowRight className="w-4 h-4" />
                  </Button>
                </div>
              </CardContent>
            </div>
          )}

          {/* ============================================================== */}
          {/* STEP 3: CORE DEMOGRAPHIC INFORMATION                           */}
          {/* ============================================================== */}
          {currentStep === 3 && (
            <div>
              <CardHeader className="bg-slate-50/70 border-b border-slate-100 p-6 md:p-8 rounded-t-[var(--radius-card)]">
                <CardTitle className="text-2xl font-heading font-bold text-slate-900">
                  Step 3: Basic Demographic Details
                </CardTitle>
                <p className="text-sm text-slate-600 mt-1">
                  Government ministries define eligibility thresholds based on residency, age, and income.
                </p>
              </CardHeader>

              <CardContent className="p-6 md:p-8 space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-x-6 gap-y-6">
                  
                  {/* Age */}
                  <div className="space-y-1.5">
                    <Label htmlFor="age">Age (in years) <span className="text-error-500">*</span></Label>
                    <Input 
                      id="age" 
                      type="number" 
                      placeholder="25" 
                      {...register("age", { valueAsNumber: true })} 
                      error={errors.age?.message}
                      className="bg-white" 
                    />
                    <p className="text-[11px] text-slate-500">Schemes specify age criteria (e.g. scholarships for 17–28 yrs, pensions for 60+ yrs).</p>
                  </div>

                  {/* Annual Income */}
                  <div className="space-y-1.5">
                    <Label htmlFor="annualIncome">Annual Household Income (₹)</Label>
                    <Input 
                      id="annualIncome" 
                      type="number" 
                      placeholder="180000" 
                      {...register("annualIncome", { valueAsNumber: true })} 
                      error={errors.annualIncome?.message}
                      className="bg-white" 
                    />
                    <p className="text-[11px] text-slate-500">Leave 0 if nil or student. Used to check economic limits (e.g. ₹2.5L, ₹8L).</p>
                  </div>

                  {/* State */}
                  <div className="space-y-1.5">
                    <Label htmlFor="state">State / Union Territory <span className="text-error-500">*</span></Label>
                    <Select 
                      id="state" 
                      {...register("state")} 
                      error={errors.state?.message} 
                      className="bg-white"
                      options={INDIAN_STATES.map(st => ({ label: st, value: st }))}
                    />
                  </div>

                  {/* District */}
                  <div className="space-y-1.5">
                    <Label htmlFor="district">District <span className="text-error-500">*</span></Label>
                    <Input 
                      id="district" 
                      placeholder="e.g. Chennai / Coimbatore / Madurai" 
                      {...register("district")} 
                      error={errors.district?.message} 
                      className="bg-white" 
                    />
                  </div>

                  {/* Gender */}
                  <div className="space-y-1.5">
                    <Label htmlFor="gender">Gender</Label>
                    <Select 
                      id="gender" 
                      {...register("gender")} 
                      className="bg-white" 
                      options={[
                        { label: "Male", value: "Male" },
                        { label: "Female", value: "Female" },
                        { label: "Other", value: "Other" },
                        { label: "Prefer not to say", value: "Prefer not to say" }
                      ]} 
                    />
                  </div>

                  {/* Social Category */}
                  <div className="space-y-1.5">
                    <Label htmlFor="socialCategory">Social Category</Label>
                    <Select 
                      id="socialCategory" 
                      {...register("socialCategory")} 
                      className="bg-white" 
                      options={[
                        { label: "General", value: "General" },
                        { label: "OBC", value: "OBC" },
                        { label: "SC", value: "SC" },
                        { label: "ST", value: "ST" },
                        { label: "Minority", value: "Minority" }
                      ]} 
                    />
                  </div>

                  {/* Residence Area */}
                  <div className="space-y-1.5">
                    <Label htmlFor="residenceArea">Area of Residence</Label>
                    <Select 
                      id="residenceArea" 
                      {...register("residenceArea")} 
                      className="bg-white" 
                      options={[
                        { label: "Urban", value: "Urban" },
                        { label: "Rural", value: "Rural" },
                        { label: "Semi-Urban", value: "Semi-Urban" }
                      ]} 
                    />
                  </div>

                  {/* Display Name (Optional) */}
                  <div className="space-y-1.5">
                    <Label htmlFor="fullName">Display Name (Optional)</Label>
                    <Input 
                      id="fullName" 
                      placeholder="Applicant (No legal name required)" 
                      {...register("fullName")} 
                      className="bg-white" 
                    />
                    <p className="text-[11px] text-slate-500">Used strictly to address your results. Legal name is not required.</p>
                  </div>

                </div>

                <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
                  <Button type="button" variant="outline" onClick={handleBack} className="flex items-center gap-1.5">
                    <ArrowLeft className="w-4 h-4" /> Back
                  </Button>
                  <Button type="button" onClick={handleNext} className="flex items-center gap-1.5 px-6">
                    Next: Adaptive Questions <ArrowRight className="w-4 h-4" />
                  </Button>
                </div>
              </CardContent>
            </div>
          )}

          {/* ============================================================== */}
          {/* STEP 4: ADAPTIVE CONDITIONAL QUESTIONS                         */}
          {/* ============================================================== */}
          {currentStep === 4 && (
            <div>
              <CardHeader className="bg-slate-50/70 border-b border-slate-100 p-6 md:p-8 rounded-t-[var(--radius-card)]">
                <CardTitle className="text-2xl font-heading font-bold text-slate-900">
                  Step 4: Circumstance-Specific Questions
                </CardTitle>
                <p className="text-sm text-slate-600 mt-1">
                  Questions adapted to the categories you selected. You can skip any questions that are not applicable.
                </p>
              </CardHeader>

              <CardContent className="p-6 md:p-8 space-y-8">
                
                {/* 1. Student Conditional Section */}
                {hasStudentCategory && (
                  <div className="p-5 rounded-[var(--radius-card)] bg-slate-50 border border-slate-200 space-y-4">
                    <div className="flex items-center gap-2 text-primary-950 font-bold text-base">
                      <GraduationCap className="w-5 h-5 text-primary-600" />
                      Education & Scholarship Details
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div className="space-y-1.5">
                        <Label htmlFor="educationLevel">Current Education Level</Label>
                        <Select
                          id="educationLevel"
                          {...register("educationLevel")}
                          className="bg-white"
                          options={[
                            { label: "School (10th / 12th)", value: "School (10th/12th)" },
                            { label: "Undergraduate (Degree / B.Tech / B.Sc)", value: "Undergraduate (Degree)" },
                            { label: "Postgraduate / Master's (M.Tech / M.Sc)", value: "Postgraduate / Master's" },
                            { label: "Technical / Engineering / AICTE Diploma", value: "Technical / Engineering / Diploma" },
                            { label: "PhD / Research Scholar", value: "PhD / Doctorate" }
                          ]}
                        />
                      </div>

                      <div className="space-y-1.5">
                        <Label htmlFor="institutionType">Institution Type</Label>
                        <Select
                          id="institutionType"
                          {...register("institutionType")}
                          className="bg-white"
                          options={[
                            { label: "Government / Aided College", value: "Government / Aided" },
                            { label: "Central University / IIT / NIT", value: "Central University" },
                            { label: "Private Recognized University / College", value: "Private Recognized" }
                          ]}
                        />
                      </div>
                    </div>
                  </div>
                )}

                {/* 2. Farmer / Agriculture Conditional Section */}
                {hasFarmerCategory && (
                  <div className="p-5 rounded-[var(--radius-card)] bg-emerald-50/40 border border-emerald-200 space-y-4">
                    <div className="flex items-center gap-2 text-emerald-950 font-bold text-base">
                      <Tractor className="w-5 h-5 text-emerald-600" />
                      Agricultural & Farming Profile
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div className="space-y-1.5">
                        <Label htmlFor="landholdingCategory">Landholding Category</Label>
                        <Select
                          id="landholdingCategory"
                          {...register("farmerDetails.landholdingCategory")}
                          className="bg-white"
                          options={[
                            { label: "Marginal (< 1 hectare / 2.5 acres)", value: "Marginal (< 1 hectare)" },
                            { label: "Small Farmer (1 to 2 hectares / 5 acres)", value: "Small Farmer (1-2 hectares)" },
                            { label: "Medium / Large Farmer (> 2 hectares)", value: "Medium / Large Farmer" },
                            { label: "Landless Cultivator / Tenant Farmer", value: "Landless / Tenant Farmer" }
                          ]}
                        />
                      </div>

                      <div className="space-y-1.5">
                        <Label htmlFor="equipmentNeed">Primary Subsidy Need</Label>
                        <Select
                          id="equipmentNeed"
                          {...register("farmerDetails.equipmentNeed")}
                          className="bg-white"
                          options={[
                            { label: "Kisan Credit Card (Low Interest Working Capital)", value: "KCC" },
                            { label: "Tractor / Farm Mechanization Subsidy", value: "SMAM Machinery" },
                            { label: "Dairy Cattle / Livestock Purchase Support", value: "Dairy & Livestock" },
                            { label: "Micro-Irrigation / Solar Pump", value: "Irrigation" }
                          ]}
                        />
                      </div>
                    </div>
                  </div>
                )}

                {/* 3. Business / MSME Conditional Section */}
                {hasBusinessCategory && (
                  <div className="p-5 rounded-[var(--radius-card)] bg-blue-50/40 border border-blue-200 space-y-4">
                    <div className="flex items-center gap-2 text-blue-950 font-bold text-base">
                      <Briefcase className="w-5 h-5 text-blue-600" />
                      Enterprise & Business Profile
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div className="space-y-1.5">
                        <Label htmlFor="businessStage">Business Stage</Label>
                        <Select
                          id="businessStage"
                          {...register("businessDetails.stage")}
                          className="bg-white"
                          options={[
                            { label: "New Proposed Business / Idea", value: "New Proposed Business" },
                            { label: "Existing Micro Enterprise (< ₹1 Cr turnover)", value: "Existing Micro Enterprise" },
                            { label: "Small / Medium Enterprise", value: "Small Enterprise" },
                            { label: "Traditional Artisan / Vishwakarma Trade", value: "Traditional Artisan" }
                          ]}
                        />
                      </div>

                      <div className="space-y-1.5">
                        <Label htmlFor="businessSector">Sector / Trade</Label>
                        <Select
                          id="businessSector"
                          {...register("businessDetails.sector")}
                          className="bg-white"
                          options={[
                            { label: "Manufacturing / Production", value: "Manufacturing" },
                            { label: "Service Provider / IT / Workshop", value: "Services" },
                            { label: "Retail / Shopkeeper / Trading", value: "Retail / Trading" },
                            { label: "Handicraft / Handloom / Artisan", value: "Traditional Craft" }
                          ]}
                        />
                      </div>
                    </div>
                  </div>
                )}

                {/* 4. Disability Support Section */}
                {hasDisabilityCategory && (
                  <div className="p-5 rounded-[var(--radius-card)] bg-purple-50/40 border border-purple-200 space-y-4">
                    <div className="flex items-center gap-2 text-purple-950 font-bold text-base">
                      <User className="w-5 h-5 text-purple-600" />
                      Disability-Related Support Provisions
                    </div>
                    <div className="space-y-3">
                      <p className="text-xs text-purple-900 leading-relaxed">
                        Government self-employment loan assistance and educational stipends for persons with disabilities typically require a UDID card or minimum 40% benchmark disability certification.
                      </p>
                      <div className="flex items-center gap-3">
                        <input
                          id="disabilityCert"
                          type="checkbox"
                          defaultChecked={true}
                          className="w-4 h-4 rounded text-purple-600 focus:ring-purple-500"
                        />
                        <label htmlFor="disabilityCert" className="text-xs font-semibold text-purple-950">
                          I possess or am applying for a government-certified disability certificate (UDID / 40%+ benchmark)
                        </label>
                      </div>
                    </div>
                  </div>
                )}

                {/* 5. Housing Support Section */}
                {hasHousingCategory && (
                  <div className="p-5 rounded-[var(--radius-card)] bg-amber-50/40 border border-amber-200 space-y-4">
                    <div className="flex items-center gap-2 text-amber-950 font-bold text-base">
                      <Home className="w-5 h-5 text-amber-600" />
                      Housing & Homeownership Details
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div className="space-y-1.5">
                        <Label htmlFor="ownsPuccaHouse">Does your family own an existing permanent (pucca) house?</Label>
                        <Select
                          id="ownsPuccaHouse"
                          className="bg-white"
                          options={[
                            { label: "No (Eligible for PMAY Housing Subsidy)", value: "no" },
                            { label: "Yes (Seeking home improvement / loan only)", value: "yes" }
                          ]}
                        />
                      </div>
                    </div>
                  </div>
                )}

                {/* 6. Women-Focused Assistance Section */}
                {hasWomanCategory && (
                  <div className="p-5 rounded-[var(--radius-card)] bg-pink-50/40 border border-pink-200 space-y-4">
                    <div className="flex items-center gap-2 text-pink-950 font-bold text-base">
                      <HeartHandshake className="w-5 h-5 text-pink-600" />
                      Women-Focused Empowerment & Enterprise Support
                    </div>
                    <p className="text-xs text-pink-900 leading-relaxed">
                      Special provisions, reduced interest concessions (e.g. Stand-Up India, Mudra Shishu/Tarun, Mahila Samridhi), and priority quotas apply for women entrepreneurs, students, and self-help group members.
                    </p>
                  </div>
                )}

                {!hasStudentCategory && !hasFarmerCategory && !hasBusinessCategory && !hasDisabilityCategory && !hasHousingCategory && !hasWomanCategory && (
                  <div className="p-8 text-center text-slate-500 bg-slate-50 rounded-[var(--radius-card)] border border-slate-200">
                    <Info className="w-8 h-8 text-primary-500 mx-auto mb-2" />
                    <p className="text-sm font-medium">No specialized sub-questions required for your selected general profile.</p>
                    <p className="text-xs text-slate-400 mt-1">You may proceed directly to the financial preferences step.</p>
                  </div>
                )}

                <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
                  <Button type="button" variant="outline" onClick={handleBack} className="flex items-center gap-1.5">
                    <ArrowLeft className="w-4 h-4" /> Back
                  </Button>
                  <Button type="button" onClick={handleNext} className="flex items-center gap-1.5 px-6">
                    Next: Assistance Goals <ArrowRight className="w-4 h-4" />
                  </Button>
                </div>
              </CardContent>
            </div>
          )}

          {/* ============================================================== */}
          {/* STEP 5: FINANCIAL ASSISTANCE PREFERENCES                       */}
          {/* ============================================================== */}
          {currentStep === 5 && (
            <div>
              <CardHeader className="bg-slate-50/70 border-b border-slate-100 p-6 md:p-8 rounded-t-[var(--radius-card)]">
                <CardTitle className="text-2xl font-heading font-bold text-slate-900">
                  Step 5: Financial Assistance Preferences
                </CardTitle>
                <p className="text-sm text-slate-600 mt-1">
                  Select the types of financial or welfare benefits you are targeting.
                </p>
              </CardHeader>

              <CardContent className="p-6 md:p-8 space-y-6">
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3" role="group" aria-label="Financial assistance types">
                  {ASSISTANCE_GOALS_LIST.map((goal) => {
                    const isSelected = selectedGoals.includes(goal);
                    return (
                      <button
                        key={goal}
                        type="button"
                        onClick={() => toggleGoal(goal)}
                        aria-pressed={isSelected}
                        className={`text-left p-3.5 rounded-xl border text-sm font-semibold transition-all flex items-center justify-between ${
                          isSelected
                            ? "bg-primary-50 text-primary-950 border-primary-500 ring-2 ring-primary-500/20"
                            : "bg-white text-slate-700 border-slate-200 hover:bg-slate-50"
                        }`}
                      >
                        <span>{goal}</span>
                        {isSelected ? (
                          <Check className="w-4 h-4 text-primary-600 shrink-0" />
                        ) : (
                          <div className="w-4 h-4 rounded-full border border-slate-300 shrink-0" />
                        )}
                      </button>
                    );
                  })}
                </div>

                {/* Conditional Desired Loan Amount */}
                {hasLoanGoal && (
                  <div className="p-5 rounded-[var(--radius-card)] bg-slate-50 border border-slate-200 space-y-2 mt-4">
                    <Label htmlFor="loanAmountRequested">Desired Loan Amount (₹)</Label>
                    <Input
                      id="loanAmountRequested"
                      type="number"
                      placeholder="e.g. 200000"
                      {...register("loanAmountRequested", { valueAsNumber: true })}
                      className="bg-white max-w-md"
                    />
                    <p className="text-[11px] text-slate-500">
                      Helps rank schemes such as Mudra (up to ₹10L), Stand-Up India (up to ₹1 Cr), or KCC crop loans.
                    </p>
                  </div>
                )}

                {/* Explanatory Callout distinguishing Grant vs Loan */}
                <div className="p-4 rounded-xl bg-blue-50/70 border border-blue-200/70 text-xs text-blue-900 flex items-start gap-3">
                  <Info className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
                  <p className="leading-relaxed">
                    <strong>Grant vs. Loan Distinction:</strong> A government <em>subsidy or scholarship</em> is non-repayable direct financial aid. A government <em>loan or credit guarantee</em> is repayable bank credit with concessional interest rates or government-backed collateral guarantees.
                  </p>
                </div>

                <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
                  <Button type="button" variant="outline" onClick={handleBack} className="flex items-center gap-1.5">
                    <ArrowLeft className="w-4 h-4" /> Back
                  </Button>
                  <Button type="button" onClick={handleNext} className="flex items-center gap-1.5 px-6">
                    Next: Review & Submit <ArrowRight className="w-4 h-4" />
                  </Button>
                </div>
              </CardContent>
            </div>
          )}

          {/* ============================================================== */}
          {/* STEP 6: REVIEW, EDIT & SUBMIT                                  */}
          {/* ============================================================== */}
          {currentStep === 6 && (
            <div>
              <CardHeader className="bg-slate-50/70 border-b border-slate-100 p-6 md:p-8 rounded-t-[var(--radius-card)]">
                <CardTitle className="text-2xl font-heading font-bold text-slate-900">
                  Step 6: Review Your Assessment Answers
                </CardTitle>
                <p className="text-sm text-slate-600 mt-1">
                  Confirm your details below. You can edit any section before discovering your matched schemes.
                </p>
              </CardHeader>

              <CardContent className="p-6 md:p-8 space-y-6">
                
                {/* Summary Table Cards */}
                <div className="space-y-4">
                  
                  {/* Section A: Selected Personas */}
                  <div className="p-4 rounded-xl bg-white border border-slate-200 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-3">
                    <div>
                      <span className="text-xs font-bold text-slate-500 uppercase tracking-wider block mb-1">
                        1. Profile & Focus Categories
                      </span>
                      <div className="flex flex-wrap gap-1.5">
                        {selectedCategories.map(cat => (
                          <Badge key={cat} variant="info" className="text-xs font-semibold">{cat}</Badge>
                        ))}
                      </div>
                    </div>
                    <Button type="button" variant="outline" size="sm" onClick={() => setCurrentStep(2)} className="w-fit text-xs">
                      <Edit3 className="w-3.5 h-3.5 mr-1" /> Edit
                    </Button>
                  </div>

                  {/* Section B: Demographics */}
                  <div className="p-4 rounded-xl bg-white border border-slate-200 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-3">
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-xs">
                      <div>
                        <span className="text-slate-500 block">Age:</span>
                        <strong className="text-slate-900">{ageVal || 25} years</strong>
                      </div>
                      <div>
                        <span className="text-slate-500 block">Annual Income:</span>
                        <strong className="text-slate-900">₹{annualIncomeVal?.toLocaleString() || 0}</strong>
                      </div>
                      <div>
                        <span className="text-slate-500 block">State:</span>
                        <strong className="text-slate-900">{selectedState || "All India"}</strong>
                      </div>
                      <div>
                        <span className="text-slate-500 block">District:</span>
                        <strong className="text-slate-900">{watch("district") || "Not specified"}</strong>
                      </div>
                    </div>
                    <Button type="button" variant="outline" size="sm" onClick={() => setCurrentStep(3)} className="w-fit text-xs shrink-0">
                      <Edit3 className="w-3.5 h-3.5 mr-1" /> Edit
                    </Button>
                  </div>

                  {/* Section C: Assistance Goals */}
                  <div className="p-4 rounded-xl bg-white border border-slate-200 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-3">
                    <div>
                      <span className="text-xs font-bold text-slate-500 uppercase tracking-wider block mb-1">
                        2. Targeted Assistance Goals
                      </span>
                      <div className="flex flex-wrap gap-1.5">
                        {selectedGoals.length > 0 ? (
                          selectedGoals.map(g => (
                            <Badge key={g} variant="default" className="text-xs">{g}</Badge>
                          ))
                        ) : (
                          <span className="text-xs text-slate-500">All government assistance types</span>
                        )}
                      </div>
                    </div>
                    <Button type="button" variant="outline" size="sm" onClick={() => setCurrentStep(5)} className="w-fit text-xs">
                      <Edit3 className="w-3.5 h-3.5 mr-1" /> Edit
                    </Button>
                  </div>

                </div>

                <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-900 flex items-start gap-2.5">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                  <p className="leading-relaxed">
                    Your profile will be matched against all 33 live government schemes in PostgreSQL using deterministic rule verification. Every result will explain exactly which criteria were satisfied.
                  </p>
                </div>

                <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
                  <Button type="button" variant="outline" onClick={handleBack} className="flex items-center gap-1.5">
                    <ArrowLeft className="w-4 h-4" /> Back
                  </Button>
                  <Button 
                    type="submit" 
                    size="lg" 
                    isLoading={isSubmitting}
                    className="flex items-center gap-2 px-8 shadow-md"
                  >
                    Discover My Eligible Schemes <Sparkles className="w-4 h-4" />
                  </Button>
                </div>
              </CardContent>
            </div>
          )}

        </form>
      </Card>

      <p className="text-xs text-center text-slate-500 mt-6 leading-relaxed">
        Personal information is processed strictly within your browser session to calculate matching rules. We never sell your data or request sensitive bank credentials.
      </p>
    </div>
  );
}
