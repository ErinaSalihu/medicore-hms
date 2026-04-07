import { Suspense, lazy } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { AppShell } from "./components/layout/AppShell.jsx";
import { ProtectedRoute } from "./components/layout/ProtectedRoute.jsx";
import { useAuthBootstrap } from "./hooks/useAuth.js";
import { useWebSocket } from "./hooks/useWebSocket.js";

const LoginPage = lazy(() => import("./pages/auth/LoginPage.jsx"));
const RegisterPage = lazy(() => import("./pages/auth/RegisterPage.jsx"));
const DashboardPage = lazy(() => import("./pages/dashboard/DashboardPage.jsx"));
const PatientsPage = lazy(() => import("./pages/patients/PatientsPage.jsx"));
const PatientDetailPage = lazy(() => import("./pages/patients/PatientDetailPage.jsx"));
const DoctorsPage = lazy(() => import("./pages/doctors/DoctorsPage.jsx"));
const AppointmentsPage = lazy(() => import("./pages/appointments/AppointmentsPage.jsx"));
const LabPage = lazy(() => import("./pages/labs/LabPage.jsx"));
const BillingPage = lazy(() => import("./pages/billing/BillingPage.jsx"));
const ReportsPage = lazy(() => import("./pages/reports/ReportsPage.jsx"));

function Fallback() {
  return (
    <div className="flex min-h-[40vh] items-center justify-center text-sm text-slate-500">Loading…</div>
  );
}

export default function App() {
  useAuthBootstrap();
  useWebSocket();

  return (
    <Suspense fallback={<Fallback />}>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route
          element={
            <ProtectedRoute>
              <AppShell />
            </ProtectedRoute>
          }
        >
          <Route path="/" element={<DashboardPage />} />
          <Route
            path="/patients"
            element={
              <ProtectedRoute roles={["admin", "staff", "doctor"]}>
                <PatientsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/patients/:id"
            element={
              <ProtectedRoute roles={["admin", "staff", "doctor"]}>
                <PatientDetailPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/doctors"
            element={
              <ProtectedRoute roles={["admin", "staff", "doctor"]}>
                <DoctorsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/appointments"
            element={
              <ProtectedRoute roles={["admin", "staff", "doctor"]}>
                <AppointmentsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/labs"
            element={
              <ProtectedRoute roles={["admin", "staff", "doctor"]}>
                <LabPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/billing"
            element={
              <ProtectedRoute roles={["admin", "staff", "doctor"]}>
                <BillingPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/reports"
            element={
              <ProtectedRoute roles={["admin", "staff", "doctor"]}>
                <ReportsPage />
              </ProtectedRoute>
            }
          />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}
