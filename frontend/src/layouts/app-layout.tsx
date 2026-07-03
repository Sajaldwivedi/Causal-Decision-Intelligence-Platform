import {
  BarChart3,
  Database,
  FlaskConical,
  GitBranch,
  LayoutDashboard,
  Lightbulb,
  Microscope,
  Network,
} from 'lucide-react';
import type { ComponentType } from 'react';
import { Link, NavLink, Outlet } from 'react-router-dom';

import { Brand } from '@/components/brand';
import { SystemStatus } from '@/components/system-status';
import { ThemeToggle } from '@/components/theme-toggle';
import { cn } from '@/lib/utils';

interface NavItem {
  label: string;
  to: string;
  icon: ComponentType<{ className?: string }>;
  /** Future modules are shown but disabled until their phase ships. */
  enabled: boolean;
}

// Sidebar mirrors the platform roadmap. Only the Overview is active in the
// foundation phase; the rest are intentional, visible placeholders.
const NAV_ITEMS: readonly NavItem[] = [
  { label: 'Overview', to: '/app', icon: LayoutDashboard, enabled: true },
  { label: 'Datasets', to: '/app/datasets', icon: Database, enabled: false },
  { label: 'Profiling', to: '/app/profiling', icon: Microscope, enabled: false },
  { label: 'Exploration', to: '/app/eda', icon: BarChart3, enabled: false },
  { label: 'Causal Inference', to: '/app/causal', icon: Network, enabled: false },
  { label: 'Simulation', to: '/app/simulation', icon: FlaskConical, enabled: false },
  { label: 'Recommendations', to: '/app/recommendations', icon: Lightbulb, enabled: false },
  { label: 'Reports', to: '/app/reports', icon: GitBranch, enabled: false },
] as const;

function SidebarItem({ item }: { item: NavItem }) {
  const Icon = item.icon;
  const base = 'flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors';

  if (!item.enabled) {
    return (
      <span
        className={cn(base, 'text-muted-foreground/50 cursor-not-allowed')}
        aria-disabled="true"
        title="Coming soon"
      >
        <Icon className="size-4" />
        <span className="flex-1">{item.label}</span>
        <span className="bg-muted text-muted-foreground rounded px-1.5 py-0.5 text-[10px] tracking-wide uppercase">
          Soon
        </span>
      </span>
    );
  }

  return (
    <NavLink
      to={item.to}
      end
      className={({ isActive }) =>
        cn(
          base,
          isActive
            ? 'bg-sidebar-accent text-sidebar-accent-foreground'
            : 'text-sidebar-foreground/70 hover:bg-sidebar-accent/60 hover:text-sidebar-foreground',
        )
      }
    >
      <Icon className="size-4" />
      {item.label}
    </NavLink>
  );
}

/** Authenticated application shell: persistent sidebar + top bar + content. */
export function AppLayout() {
  return (
    <div className="bg-background flex min-h-dvh">
      <aside className="bg-sidebar border-sidebar-border hidden w-64 shrink-0 flex-col border-r md:flex">
        <div className="border-sidebar-border flex h-14 items-center border-b px-4">
          <Link to="/" aria-label="Delphi home">
            <Brand />
          </Link>
        </div>
        <nav className="flex flex-1 flex-col gap-1 p-3">
          {NAV_ITEMS.map((item) => (
            <SidebarItem key={item.label} item={item} />
          ))}
        </nav>
        <div className="border-sidebar-border border-t p-4">
          <SystemStatus />
        </div>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="border-border/60 bg-background/80 sticky top-0 z-30 flex h-14 items-center justify-between border-b px-6 backdrop-blur">
          <h1 className="text-sm font-semibold tracking-tight">Workspace</h1>
          <ThemeToggle />
        </header>
        <main className="flex-1 p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
