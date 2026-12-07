import axios from "axios";

export const TOKEN_KEY = "founderreach_access_token";

const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_BASE_URL || "/api/v1",
  timeout: 60000,
});

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem(TOKEN_KEY);

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

api.interceptors.response.use(
  (response) => response,

  (error) => {
    if (
      error.response?.status === 401 &&
      !error.config?.url?.includes("/auth/login")
    ) {
      sessionStorage.removeItem(TOKEN_KEY);

      window.dispatchEvent(
        new Event("founderreach:unauthorized")
      );
    }

    return Promise.reject(error);
  }
);

export function getErrorMessage(
  error: unknown
): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;

    if (typeof detail === "string") {
      return detail;
    }

    if (Array.isArray(detail)) {
      return detail
        .map((item) => item.msg || "Invalid input")
        .join(". ");
    }

    if (
      detail &&
      typeof detail.message === "string"
    ) {
      return detail.message;
    }

    if (!error.response) {
      return "Unable to connect to the server. Please try again.";
    }
  }

  return "Something went wrong. Please try again.";
}

export default api;