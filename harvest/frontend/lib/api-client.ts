import axios, { type AxiosInstance } from "axios";

export interface UserResponse {
  id: string;
  email: string;
  username: string;
  role: string;
  wallet_address: string | null;
  balance: number;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface NodeResponse {
  id: string;
  owner_id: string;
  name: string;
  status: string;
  cpu_cores: number;
  ram_gb: number;
  gpu_model: string | null;
  gpu_vram_gb: number | null;
  disk_gb: number;
  bandwidth_mbps: number;
  uptime_seconds: number;
  total_earned: number;
  hourly_rate: number;
  created_at: string;
}

export interface TaskResponse {
  id: string;
  title: string;
  type: string;
  status: string;
  docker_image: string;
  command: string;
  cpu_required: number;
  ram_required: number;
  gpu_required: boolean;
  timeout_seconds: number;
  cost: number;
  node_id: string | null;
  owner_id: string;
  output: string | null;
  error: string | null;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
}

export interface TransactionResponse {
  id: string;
  type: string;
  amount: number;
  status: string;
  signature: string | null;
  created_at: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
}

export interface StatsResponse {
  total_nodes: number;
  active_nodes: number;
  total_tasks: number;
  completed_tasks: number;
  total_sol_distributed: number;
  total_users: number;
}

const baseURL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

function createApiClient(): AxiosInstance {
  const instance = axios.create({
    baseURL,
    headers: {
      "Content-Type": "application/json",
    },
  });

  instance.interceptors.request.use((config) => {
    if (typeof window !== "undefined") {
      const token = localStorage.getItem("auth_token");
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    }
    return config;
  });

  instance.interceptors.response.use(
    (response) => response,
    (error) => {
      if (error.response?.status === 401 && typeof window !== "undefined") {
        localStorage.removeItem("auth_token");
        localStorage.removeItem("refresh_token");
        window.location.href = "/login";
      }
      return Promise.reject(error);
    }
  );

  return instance;
}

const http = createApiClient();

export const apiClient = {
  auth: {
    register(data: { email: string; username: string; password: string }) {
      return http.post<TokenResponse>("/auth/register", data);
    },
    login(data: { email: string; password: string }) {
      return http.post<TokenResponse>("/auth/login", data);
    },
    refresh(token: string) {
      return http.post<TokenResponse>("/auth/refresh", {
        refresh_token: token,
      });
    },
    getMe() {
      return http.get<UserResponse>("/auth/me");
    },
  },
  nodes: {
    list() {
      return http.get<NodeResponse[]>("/nodes");
    },
    register(data: {
      name: string;
      cpu_cores: number;
      ram_gb: number;
      gpu_model?: string;
      gpu_vram_gb?: number;
      disk_gb: number;
      bandwidth_mbps: number;
    }) {
      return http.post<NodeResponse>("/nodes/register", data);
    },
    getAvailable() {
      return http.get<NodeResponse[]>("/nodes/available");
    },
    update(id: string, data: Partial<{ name: string; hourly_rate: number }>) {
      return http.put<NodeResponse>(`/nodes/${id}`, data);
    },
    remove(id: string) {
      return http.delete(`/nodes/${id}`);
    },
  },
  tasks: {
    create(data: {
      title: string;
      type: string;
      docker_image: string;
      command: string;
      cpu_required: number;
      ram_required: number;
      gpu_required: boolean;
      timeout_seconds: number;
    }) {
      return http.post<TaskResponse>("/tasks", data);
    },
    list(page = 1, perPage = 20) {
      return http.get<PaginatedResponse<TaskResponse>>("/tasks", {
        params: { page, per_page: perPage },
      });
    },
    get(id: string) {
      return http.get<TaskResponse>(`/tasks/${id}`);
    },
    cancel(id: string) {
      return http.post<TaskResponse>(`/tasks/${id}/cancel`);
    },
  },
  wallet: {
    getBalance() {
      return http.get<{ balance: number }>("/payments/balance");
    },
    deposit(data: { amount: number; signature: string }) {
      return http.post<TransactionResponse>("/payments/deposit", data);
    },
    withdraw(data: { amount: number; wallet_address: string }) {
      return http.post<TransactionResponse>("/payments/withdraw", data);
    },
    getTransactions(page = 1) {
      return http.get<PaginatedResponse<TransactionResponse>>(
        "/payments/transactions",
        { params: { page } }
      );
    },
  },
  admin: {
    getNodes() {
      return http.get<NodeResponse[]>("/admin/nodes");
    },
    getUsers() {
      return http.get<UserResponse[]>("/admin/users");
    },
  },
  stats: {
    get() {
      return http.get<StatsResponse>("/stats");
    },
  },
};
