import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { Layout } from './components/Layout';
import { LoginPage } from './pages/LoginPage';
import { DashboardPage } from './pages/DashboardPage';
import { StudentsPage } from './pages/StudentsPage';
import { StudentDetailsPage } from './pages/StudentDetailsPage';
import { ConsentEnrollmentPage } from './pages/ConsentEnrollmentPage';
import { ClassroomsPage } from './pages/ClassroomsPage';
import { ClassroomDetailsPage } from './pages/ClassroomDetailsPage';
import { CamerasPage } from './pages/CamerasPage';
import { SubjectsPage } from './pages/SubjectsPage';
import { SessionsPage } from './pages/SessionsPage';
import { LiveAttendancePage } from './pages/LiveAttendancePage';
import { AttendanceHistoryPage } from './pages/AttendanceHistoryPage';
import { ReportsPage } from './pages/ReportsPage';
import { SettingsPage } from './pages/SettingsPage';

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<LoginPage />} />

          <Route element={<Layout />}>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/students" element={<StudentsPage />} />
            <Route path="/students/:id" element={<StudentDetailsPage />} />
            <Route path="/enrollment" element={<ConsentEnrollmentPage />} />
            <Route path="/classrooms" element={<ClassroomsPage />} />
            <Route path="/classrooms/:id" element={<ClassroomDetailsPage />} />
            <Route path="/cameras" element={<CamerasPage />} />
            <Route path="/subjects" element={<SubjectsPage />} />
            <Route path="/sessions" element={<SessionsPage />} />
            <Route path="/live-attendance" element={<LiveAttendancePage />} />
            <Route path="/attendance-history" element={<AttendanceHistoryPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
};

export default App;
