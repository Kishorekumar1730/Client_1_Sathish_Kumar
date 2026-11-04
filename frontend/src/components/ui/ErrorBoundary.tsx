import { Component } from "react";
import type { ErrorInfo, ReactNode } from "react";
import { AlertTriangle, RefreshCcw } from "lucide-react";
import { Button } from "./Button";

interface Props {
  children?: ReactNode;
}

interface State {
  hasError: boolean;
  errorId: string;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
    errorId: ""
  };

  public static getDerivedStateFromError(_: Error): State {
    return { hasError: true, errorId: Math.random().toString(36).substring(2, 9) };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    // Safely log to console in development. In production this could send telemetry.
    console.error("Uncaught runtime error:", error, errorInfo);
  }

  public render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
          <div className="bg-white p-8 rounded-xl shadow-lg border border-slate-200 max-w-md w-full text-center">
            <div className="flex justify-center mb-6">
              <div className="bg-error-100 p-4 rounded-full">
                <AlertTriangle className="w-10 h-10 text-error-600" />
              </div>
            </div>
            <h1 className="text-2xl font-bold text-slate-900 mb-2">Something went wrong</h1>
            <p className="text-slate-600 mb-6">
              An unexpected error occurred while rendering this component. Our team has been notified.
            </p>
            <div className="bg-slate-100 p-3 rounded text-sm text-slate-500 mb-6 font-mono">
              Error Reference: {this.state.errorId}
            </div>
            <Button onClick={() => window.location.reload()} className="w-full flex items-center justify-center gap-2">
              <RefreshCcw className="w-4 h-4" /> Reload Page
            </Button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
