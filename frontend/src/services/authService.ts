import { apiClient } from "./apiClient";
import type { LoginFormData } from "../schemas/forms";

const TOKEN_KEY = "admin_access_token";

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export const authService = {
  async login(credentials: LoginFormData): Promise<TokenResponse> {
    // OAuth2 expects form-urlencoded data
    const formData = new URLSearchParams();
    formData.append("username", credentials.email);
    formData.append("password", credentials.password);
    
    const response = await apiClient.post<any, TokenResponse>("/auth/login", formData, {
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
    });
    
    this.setToken(response.access_token);
    return response;
  },

  logout(): void {
    localStorage.removeItem(TOKEN_KEY);
    window.location.href = "/admin/login";
  },

  setToken(token: string): void {
    localStorage.setItem(TOKEN_KEY, token);
  },

  getToken(): string | null {
    return localStorage.getItem(TOKEN_KEY);
  },

  isAuthenticated(): boolean {
    return !!this.getToken();
  }
};
