import React from "react";
import { cn } from "../../utils/cn";

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  error?: string;
}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ className, type, error, ...props }, ref) => {
    return (
      <div className="w-full">
        <input
          type={type}
          id={props.id}
          className={cn(
            "flex h-10 w-full rounded-md border bg-white px-3 py-2 text-sm text-slate-900 transition-colors file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-slate-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-600 focus-visible:border-primary-600 disabled:cursor-not-allowed disabled:bg-slate-50 disabled:text-slate-500",
            error ? "border-error-500 focus-visible:ring-error-600 focus-visible:border-error-600" : "border-slate-300 hover:border-slate-400",
            className
          )}
          aria-invalid={!!error}
          aria-errormessage={error ? `${props.id}-error` : undefined}
          aria-required={props.required}
          ref={ref}
          {...props}
        />
        {error && (
          <span id={`${props.id}-error`} className="text-xs font-semibold text-error-700 mt-1 inline-block" role="alert">
            {error}
          </span>
        )}
      </div>
    );
  }
);
Input.displayName = "Input";
