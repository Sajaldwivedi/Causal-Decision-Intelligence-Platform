import type { ComponentType } from 'react';
import {
  BarChart3,
  Database,
  FlaskConical,
  GitBranch,
  LayoutDashboard,
  Lightbulb,
  Microscope,
  Network,
  Sigma,
} from 'lucide-react';

export interface NavItem {
  label: string;
  to: string;
  icon: ComponentType<{ className?: string }>;
  /** Future modules are shown but disabled until their phase ships. */
  enabled: boolean;
  /** Reserved for Phase 2 RBAC / feature flags. */
  feature?: string;
}

/** Sidebar navigation mirrors the platform roadmap. */
export const APP_NAV_ITEMS: readonly NavItem[] = [
  { label: 'Overview', to: '/app', icon: LayoutDashboard, enabled: true, feature: 'overview' },
  { label: 'Datasets', to: '/app/datasets', icon: Database, enabled: true, feature: 'datasets' },
  { label: 'Statistics', to: '/app/datasets', icon: Sigma, enabled: true, feature: 'statistics' },
  { label: 'Profiling', to: '/app/profiling', icon: Microscope, enabled: false, feature: 'profiling' },
  { label: 'Exploration', to: '/app/eda', icon: BarChart3, enabled: false, feature: 'eda' },
  { label: 'Causal Inference', to: '/app/causal', icon: Network, enabled: false, feature: 'causal' },
  { label: 'Simulation', to: '/app/simulation', icon: FlaskConical, enabled: false, feature: 'simulation' },
  {
    label: 'Recommendations',
    to: '/app/recommendations',
    icon: Lightbulb,
    enabled: false,
    feature: 'recommendations',
  },
  { label: 'Reports', to: '/app/reports', icon: GitBranch, enabled: false, feature: 'reports' },
] as const;
