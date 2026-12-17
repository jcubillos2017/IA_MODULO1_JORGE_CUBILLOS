import { createBrowserRouter, Navigate } from "react-router-dom";

import DashboardLayout from "@/layouts/DashboardLayout";
import ErrorBoundary from "@/routes/ErrorBoundary";
import DashboardHomeView from "@/views/DashboardHomeView";
import DashboardView from "@/views/DashboardView";
import CategoryRulesView from "@/features/category-rules/CategoryRulesView";
import UsersView from "@/features/users/UsersView";
import UploadExcelView from "@/features/tickets/UploadExcelView";
import CargasView from "@/features/tickets/CargasView";
import CargaPorPropietarioView from "@/features/dashboard/CargaPorPropietarioView";
import ComparativoView from "@/features/dashboard/ComparativoView";

// Sin inicio de sesión: la aplicación abre directamente en el dashboard.
export const router = createBrowserRouter([
  {
    path: "/",
    element: <Navigate to="/dashboard" replace />,
    errorElement: <ErrorBoundary />,
  },
  {
    element: <DashboardLayout />,
    errorElement: <ErrorBoundary />,
    children: [
      { path: "/dashboard", element: <DashboardHomeView /> },
      { path: "/informe-mensual", element: <DashboardView /> },
      { path: "/admin/category-rules", element: <CategoryRulesView /> },
      { path: "/admin/users", element: <UsersView /> },
      { path: "/admin/upload-excel", element: <UploadExcelView /> },
      { path: "/admin/cargas", element: <CargasView /> },
      { path: "/carga-por-propietario", element: <CargaPorPropietarioView /> },
      { path: "/comparativo", element: <ComparativoView /> },
    ],
  },
  {
    path: "*",
    element: <Navigate to="/" replace />,
  },
]);
