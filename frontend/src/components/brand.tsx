import { cn } from '@/lib/utils';

/**
 * The Delphi wordmark with a minimal geometric mark. Kept as a component so the
 * brand is defined once and reused across marketing and app chrome.
 */
export function Brand({ className }: { className?: string }) {
  return (
    <div className={cn('flex items-center gap-2', className)}>
      <div className="bg-primary text-primary-foreground flex size-7 items-center justify-center rounded-md">
        <svg viewBox="0 0 24 24" className="size-4" fill="none" aria-hidden="true">
          <path
            d="M12 3l7 4v6c0 4-3 6-7 8-4-2-7-4-7-8V7l7-4z"
            stroke="currentColor"
            strokeWidth="1.75"
            strokeLinejoin="round"
          />
          <path
            d="M9 12l2 2 4-4"
            stroke="currentColor"
            strokeWidth="1.75"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </div>
      <span className="text-base font-semibold tracking-tight">Delphi</span>
    </div>
  );
}
