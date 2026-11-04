import { z } from "zod";

export const adaptiveEligibilitySchema = z.object({
  fullName: z.string().optional(),
  age: z.number().min(1, "Please enter a valid age").max(120, "Age must be 120 or under"),
  gender: z.string().optional(),
  state: z.string().min(2, "State is required"),
  district: z.string().min(2, "District is required"),
  annualIncome: z.number().min(0, "Income cannot be negative").optional(),
  socialCategory: z.string().optional(),
  occupation: z.string().optional(),
  loanAmountRequested: z.number().optional().nullable(),
  
  // Adaptive Categories & Needs
  categories: z.array(z.string()),
  residenceArea: z.string().optional(),
  
  // Conditional Profile Details
  educationLevel: z.string().optional(),
  courseType: z.string().optional(),
  institutionType: z.string().optional(),
  
  farmerDetails: z.object({
    landholdingCategory: z.string().optional(),
    activity: z.array(z.string()).optional(),
    equipmentNeed: z.string().optional(),
  }).optional(),

  businessDetails: z.object({
    stage: z.string().optional(),
    sector: z.string().optional(),
    fundingRange: z.string().optional(),
    isMsmeRegistered: z.string().optional(),
  }).optional(),

  disabilityDetails: z.object({
    isApplicable: z.boolean().optional(),
    certifiedPercentage: z.number().optional(),
  }).optional(),

  housingDetails: z.object({
    ownsPuccaHouse: z.boolean().optional(),
    seeking: z.string().optional(),
  }).optional(),

  // Financial Assistance Preferences
  assistanceGoals: z.array(z.string()),
});

export type AdaptiveEligibilityFormData = z.infer<typeof adaptiveEligibilitySchema>;
export type EligibilityFormData = AdaptiveEligibilityFormData;

// Backwards-compatible legacy schema definition
export const eligibilitySchema = adaptiveEligibilitySchema;

export const enquirySchema = z.object({
  schemeId: z.string(),
  fullName: z.string().min(2, "Full name is required"),
  phone: z.string().regex(/^[0-9]{10}$/, "Must be a valid 10-digit phone number"),
  email: z.string().email("Invalid email address").optional().or(z.literal('')),
  location: z.string().min(2, "Location/District is required"),
  requestedAmount: z.number().optional().nullable(),
  additionalNotes: z.string().optional(),
});

export type EnquiryFormData = z.infer<typeof enquirySchema>;

export const loginSchema = z.object({
  email: z.string().email("Invalid email address"),
  password: z.string().min(6, "Password must be at least 6 characters")
});

export type LoginFormData = z.infer<typeof loginSchema>;
