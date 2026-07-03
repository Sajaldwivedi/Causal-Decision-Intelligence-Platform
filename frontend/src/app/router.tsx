import { createBrowserRouter } from 'react-router-dom';

import { AppLayout } from '@/layouts/app-layout';
import { MarketingLayout } from '@/layouts/marketing-layout';
import { DashboardPage } from '@/pages/dashboard/dashboard-page';
import { LandingPage } from '@/pages/landing/landing-page';
import { NotFoundPage } from '@/pages/not-found/not-found-page';

/**
 * Application route table. Two shells: a public marketing layout and the
 * authenticated app layout. Feature routes will be added under `/app` as their
 * phases ship, keeping route definitions centralised and reviewable.
 */
export const router = createBrowserRouter([
  {
    path: '/',
    element: <MarketingLayout />,
    children: [{ index: true, element: <LandingPage /> }],
  },
  {
    path: '/app',
    element: <AppLayout />,
    children: [{ index: true, element: <DashboardPage /> }],
  },
  { path: '*', element: <NotFoundPage /> },
]);
