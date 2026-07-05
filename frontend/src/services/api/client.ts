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

const REQUEST_ID_HEADER = 'X-Request-ID';

function createRequestId(): string {
  return crypto.randomUUID();
}

/**
 * Thin, typed wrapper around `fetch`.
 *
 * Responsibilities: prefix the configured base URL, propagate correlation IDs,
 * include credentials for future cookie/session auth, parse JSON, and normalise
 * backend error envelopes into a typed {@link ApiError}.
 */
export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const requestId = createRequestId();
  const response = await fetch(`${env.apiBaseUrl}${path}`, {
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      [REQUEST_ID_HEADER]: requestId,
      ...init?.headers,
    },
    ...init,
  });

  if (!response.ok) {
    let code: string | undefined;
    let requestIdFromServer: string | undefined;
    let message = `Request failed with status ${response.status}`;
    try {
      const body = (await response.json()) as BackendErrorEnvelope;
      code = body.error?.code;
      requestIdFromServer = body.error?.request_id ?? response.headers.get(REQUEST_ID_HEADER) ?? undefined;
      message = body.error?.message ?? message;
    } catch {
      requestIdFromServer = response.headers.get(REQUEST_ID_HEADER) ?? undefined;
    }
    throw new ApiError(response.status, message, code, requestIdFromServer ?? requestId);
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}
