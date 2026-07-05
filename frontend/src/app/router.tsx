import { lazy, Suspense } from 'react';
import { createBrowserRouter } from 'react-router-dom';

import { ProtectedRoute } from '@/app/routes/protected-route';
import { AppRouteFallback } from '@/app/routes/route-fallback';
import { AppLayout } from '@/layouts/app-layout';
import { MarketingLayout } from '@/layouts/marketing-layout';
import { LandingPage } from '@/pages/landing/landing-page';
import { NotFoundPage } from '@/pages/not-found/not-found-page';

const DashboardPage = lazy(() =>
  import('@/pages/dashboard/dashboard-page').then((module) => ({
    default: module.DashboardPage,
  })),
);

/**
 * Application route table. App routes are lazy-loaded so future analytics modules
 * do not inflate the initial marketing bundle.
 */
export const router = createBrowserRouter([
  {
    path: '/',
    element: <MarketingLayout />,
    children: [{ index: true, element: <LandingPage /> }],
  },
  {
    path: '/app',
    element: <ProtectedRoute />,
    children: [
      {
        element: <AppLayout />,
        children: [
          {
            index: true,
            element: (
              <Suspense fallback={<AppRouteFallback />}>
                <DashboardPage />
              </Suspense>
            ),
          },
        ],
      },
    ],
  },
  { path: '*', element: <NotFoundPage /> },
]);
