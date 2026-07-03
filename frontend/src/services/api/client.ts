import { env } from '@/config/env';

/** Error thrown for non-2xx API responses, carrying the parsed envelope. */
export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
    public readonly code?: string,
    public readonly requestId?: string,
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

interface BackendErrorEnvelope {
  error?: { code?: string; message?: string; request_id?: string };
}

/**
 * Thin, typed wrapper around `fetch`.
 *
 * Responsibilities: prefix the configured base URL, send/parse JSON, and
 * normalise backend error envelopes into a typed {@link ApiError}. Kept
 * framework-agnostic so it can be consumed by TanStack Query, tests, or scripts.
 */
export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${env.apiBaseUrl}${path}`, {
    headers: { 'Content-Type': 'application/json', ...init?.headers },
    ...init,
  });

  if (!response.ok) {
    let code: string | undefined;
    let requestId: string | undefined;
    let message = `Request failed with status ${response.status}`;
    try {
      const body = (await response.json()) as BackendErrorEnvelope;
      code = body.error?.code;
      requestId = body.error?.request_id;
      message = body.error?.message ?? message;
    } catch {
      // Non-JSON error body; keep the default message.
    }
    throw new ApiError(response.status, message, code, requestId);
  }

  // 204 No Content and empty bodies resolve to undefined.
  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}
