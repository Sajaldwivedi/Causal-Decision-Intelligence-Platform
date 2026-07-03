import { apiFetch } from '@/services/api/client';

export type HealthStatus = 'healthy' | 'degraded' | 'unhealthy';

export interface ComponentHealth {
  name: string;
  status: HealthStatus;
  detail: string | null;
  latency_ms: number | null;
}

export interface HealthResponse {
  status: HealthStatus;
  components: ComponentHealth[];
}

export interface VersionResponse {
  name: string;
  version: string;
  environment: string;
}

/** Fetch aggregate readiness (backend `GET /api/v1/health`). */
export function getHealth(): Promise<HealthResponse> {
  return apiFetch<HealthResponse>('/api/v1/health');
}

/** Fetch service version metadata (backend `GET /api/v1/version`). */
export function getVersion(): Promise<VersionResponse> {
  return apiFetch<VersionResponse>('/api/v1/version');
}
