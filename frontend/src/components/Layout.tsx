import React from 'react';
import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Header } from './Header';
import { Sidebar } from './Sidebar';

export const Layout: React.FC = () => {
  const { isAuthenticated, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return (
      <div style={{ height: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#0f172a', color: '#38bdf8' }}>
        <p>Loading application...</p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  const getPageTitle = (pathname: string) => {
    switch (pathname) {
      case '/': return 'Dashboard Analytics';
      case '/students': return 'Student Management';
      case '/enrollment': return 'Biometric Consent & Face Enrollment';
      case '/classrooms': return 'Classroom Layouts & Seats';
      case '/cameras': return 'Camera Telemetry & Coverage';
      case '/subjects': return 'Subject Directory';
      case '/sessions': return 'Class Session Management';
      case '/live-attendance': return 'Live Real-Time Attendance Monitor';
      case '/attendance-history': return 'Attendance Records & History';
      case '/reports': return 'CSV Attendance Reports';
      case '/settings': return 'System & Profile Settings';
      default: return 'Smart Classroom System';
    }
  };

  return (
    <div style={{ display: 'flex', minHeight: '100vh', background: '#0f172a' }}>
      <Sidebar />
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minWidth: 0 }}>
        <Header title={getPageTitle(location.pathname)} />
        <main style={{ flex: 1, padding: '32px', overflowY: 'auto' }}>
          <Outlet />
        </main>
      </div>
    </div>
  );
};
