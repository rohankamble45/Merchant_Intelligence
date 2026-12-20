import type { ApiEnvelope } from "../types/api";

const defaultApiBaseUrl =
  typeof window !== "undefined"
    ? `http://${window.location.hostname}:8000`
    : "http://127.0.0.1:8000";

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || defaultApiBaseUrl
).replace(/\/$/, "");

export class ApiClientError extends Error {
  constructor(
    message: string,
    readonly status: number,
    readonly code: string,
  ) {
    super(message);
    this.name = "ApiClientError";
  }
}

export async function apiRequest<T>(
  path: string,
  init?: RequestInit,
): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      credentials: "include",
      headers: { Accept: "application/json", ...init?.headers },
    });
  } catch {
    throw new ApiClientError(
      "Can’t reach the service. Check your connection and try again.",
      0,
      "NETWORK_ERROR",
    );
  }

  let envelope: ApiEnvelope<T>;
  try {
    envelope = (await response.json()) as ApiEnvelope<T>;
  } catch {
    throw new ApiClientError(
      "The service returned an unreadable response.",
      response.status,
      "INVALID_RESPONSE",
    );
  }
  if (envelope.status !== "success" || envelope.data === null) {
    throw new ApiClientError(
      envelope.error?.message ?? "The service could not complete this request.",
      response.status,
      envelope.error?.code ?? "API_ERROR",
    );
  }
  return envelope.data;
}
