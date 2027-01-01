// app.routes.ts
export const routes: Routes = [
  {
    path: 'dashboard-v1',
    loadComponent: () => import('./features/dashboard-v1/dashboard-v1')
      .then(m => m.Dashboardv1Component)
  },
  {
    path: 'compliance-audit',
    loadComponent: () => import('./features/compliance-audit/compliance-audit')
      .then(m => m.ComplianceAuditComponent)
  },
  // ... 21 more routes
];
