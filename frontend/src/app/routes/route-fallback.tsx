/** Suspense fallback shown while lazy-loaded app routes are loading. */
export function AppRouteFallback() {
  return (
    <div className="text-muted-foreground flex min-h-[40vh] items-center justify-center text-sm">
      Loading workspace…
    </div>
  );
}
