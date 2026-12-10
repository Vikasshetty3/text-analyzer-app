export const API_BASE_URL = (
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
).replace(/\/+$/, "");

export interface User {
  id: number;
  email: string;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

export interface Submission {
  id: number;
  user_id: number;
  texts: string[];
  analysis: string;
  analysis_word_count: number;
  cached: boolean;
  created_at: string;
}

export interface PaginatedSubmissions {
  items: Submission[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request<T>(
  path: string,
  options: RequestInit & { token?: string | null } = {}
): Promise<T> {
  const { token, headers, ...rest } = options;
  const mergedHeaders: Record<string, string> = {
    "Content-Type": "application/json",
    ...(headers as Record<string, string> | undefined),
  };
  if (token) {
    mergedHeaders.Authorization = `Bearer ${token}`;
  }

  let res: Response;
  try {
    res = await fetch(`${API_BASE_URL}${path}`, {
      ...rest,
      headers: mergedHeaders,
    });
  } catch {
    throw new ApiError(
      "Unable to reach the backend server. Please verify the API is running.",
      0
    );
  }

  let data: Record<string, unknown> | null = null;
  try {
    data = (await res.json()) as Record<string, unknown>;
  } catch {
    data = null;
  }

  if (!res.ok) {
    const detail =
      typeof data?.detail === "string"
        ? data.detail
        : `Request failed with status ${res.status}`;
    throw new ApiError(detail, res.status);
  }

  return data as T;
}

export function signup(email: string, password: string): Promise<TokenResponse> {
  return request<TokenResponse>("/api/auth/signup", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function login(email: string, password: string): Promise<TokenResponse> {
  return request<TokenResponse>("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function logout(token: string): Promise<{ message: string }> {
  return request<{ message: string }>("/api/auth/logout", {
    method: "POST",
    token,
  });
}

export function getMe(token: string): Promise<User> {
  return request<User>("/api/auth/me", {
    method: "GET",
    token,
  });
}

export function createSubmission(
  token: string,
  texts: string[]
): Promise<Submission> {
  return request<Submission>("/api/submissions", {
    method: "POST",
    token,
    body: JSON.stringify({ texts }),
  });
}

export function listSubmissions(
  token: string,
  page = 1,
  pageSize = 5
): Promise<PaginatedSubmissions> {
  return request<PaginatedSubmissions>(
    `/api/submissions?page=${page}&page_size=${pageSize}`,
    {
      method: "GET",
      token,
    }
  );
}
