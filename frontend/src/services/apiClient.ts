import axios, { AxiosError } from "axios";

// Read from Vite's env vars
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 10000, // 10 second timeout
});

// Normalized Error Type
export interface ApiError {
  status: "error";
  message: string;
  code?: string;
  details?: any;
}

// Inject token into request headers
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("admin_access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Intercept responses to normalize errors
apiClient.interceptors.response.use(
  (response) => {
    // Return standard success response data
    return response.data;
  },
  (error: AxiosError) => {
    // 1. Pass through cancelled / aborted requests directly so components can ignore them
    if (axios.isCancel(error) || error.code === "ERR_CANCELED" || error.name === "CanceledError") {
      return Promise.reject(error);
    }

    const normalizedError: ApiError = {
      status: "error",
      message: "An unexpected error occurred. Please try again.",
    };

    if (error.response) {
      // The request was made and the server responded with a status code outside 2xx
      const status = error.response.status;
      const serverData = error.response.data as any;

      if (status === 400) {
        normalizedError.message = "Please review your information and correct the highlighted fields.";
        normalizedError.code = "BAD_REQUEST";
        if (serverData?.message) {
          normalizedError.message = serverData.message;
        } else if (typeof serverData?.detail === "string") {
          normalizedError.message = serverData.detail;
        } else if (serverData?.detail) {
          normalizedError.details = serverData.detail;
        }
      } else if (status === 401) {
        normalizedError.message = "You must be logged in to perform this action. Session expired.";
        normalizedError.code = "UNAUTHORIZED";
        // Force logout if token is invalid or expired
        localStorage.removeItem("admin_access_token");
        if (window.location.pathname.startsWith("/admin") && window.location.pathname !== "/admin/login") {
          window.location.href = "/admin/login";
        }
      } else if (status === 403) {
        normalizedError.message = "You do not have permission to access this resource.";
        normalizedError.code = "FORBIDDEN";
      } else if (status === 404) {
        normalizedError.message = "The requested resource could not be found.";
        normalizedError.code = "NOT_FOUND";
      } else if (status === 422) {
        normalizedError.message = "Please review your information and correct the highlighted fields.";
        normalizedError.code = "UNPROCESSABLE_ENTITY";
        normalizedError.details = serverData?.detail;
        if (Array.isArray(serverData?.detail) && serverData.detail.length > 0) {
          const firstErr = serverData.detail[0];
          const field = firstErr.loc ? firstErr.loc[firstErr.loc.length - 1] : "field";
          normalizedError.message = `Validation error on ${field}: ${firstErr.msg}`;
        }
      } else if (status >= 500) {
        normalizedError.message = "The recommendation service is temporarily unavailable. Please try again shortly.";
        normalizedError.code = "SERVER_ERROR";
      } else if (serverData && serverData.message) {
        normalizedError.message = serverData.message;
      }
    } else if (error.request) {
      // The request was made but no response was received (Network / Connection error)
      normalizedError.message = "Unable to connect to the server. Please check your connection and try again.";
      normalizedError.code = "NETWORK_ERROR";
    }

    return Promise.reject(normalizedError);
  }
);
