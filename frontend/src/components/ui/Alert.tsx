import React from "react";
import { AlertTriangle, XCircle, Info } from "lucide-react";
import { cn } from "../../utils/cn";

interface AlertProps {
  type: "error" | "warning" | "info" | "success";
  title?: string;
  message: string;
  className?: string;
}

const styles = {
  error: "bg-error-50 text-error-800 border-error-200 border-l-4 border-l-error-600",
  warning: "bg-warning-50 text-warning-800 border-warning-200 border-l-4 border-l-warning-600",
  info: "bg-info-50 text-info-800 border-info-200 border-l-4 border-l-info-600",
  success: "bg-success-50 text-success-800 border-success-200 border-l-4 border-l-success-600",
};

const icons = {
  error: <XCircle className="w-5 h-5 text-error-600 shrink-0" />,
  warning: <AlertTriangle className="w-5 h-5 text-warning-600 shrink-0" />,
  info: <Info className="w-5 h-5 text-info-600 shrink-0" />,
  success: <Info className="w-5 h-5 text-success-600 shrink-0" />,
};

export const Alert: React.FC<AlertProps> = ({ type, title, message, className }) => {
  return (
    <div className={cn("p-4 rounded-md border shadow-2xs flex items-start gap-3", styles[type], className)} role={type === "error" || type === "warning" ? "alert" : "status"}>
      <div className="shrink-0 mt-0.5">{icons[type]}</div>
      <div className="flex-1 text-sm">
        {title && <h4 className="font-bold mb-1 leading-snug">{title}</h4>}
        <p className="leading-relaxed opacity-95">{message}</p>
      </div>
    </div>
  );
};
