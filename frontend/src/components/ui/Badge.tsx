import React from "react";
import { cn } from "../../utils/cn";

export interface BadgeProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: "default" | "success" | "warning" | "error" | "info" | "outline";
}

export function Badge({ className, variant = "default", ...props }: BadgeProps) {
  const variants = {
    default: "bg-slate-100 text-slate-800 border-slate-200",
    success: "bg-success-50 text-success-700 border-success-200",
    warning: "bg-warning-50 text-warning-700 border-warning-200",
    error: "bg-error-50 text-error-700 border-error-200",
    info: "bg-info-50 text-info-700 border-info-200",
    outline: "text-slate-700 border-slate-300 bg-white",
  };

  return (
    <div
      className={cn(
        "inline-flex items-center gap-1 rounded-[4px] border px-2 py-0.5 text-xs font-semibold leading-normal transition-colors",
        variants[variant],
        className
      )}
      {...props}
    />
  );
}
