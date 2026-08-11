import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Users,
  UserCheck,
  Building2,
  Camera,
  BookOpen,
  Calendar,
  Radio,
  History,
  FileSpreadsheet,
  Settings,
  ShieldAlert,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const Sidebar: React.FC = () => {
  const { user } = useAuth();
  const isAdmin = user?.role === 'ADMIN' || user?.role === 'SUPER_ADMIN';

  const links = [
    { to: '/', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/students', label: 'Students', icon: Users },
    { to: '/enrollment', label: 'Biometric Consent', icon: UserCheck },
    { to: '/classrooms', label: 'Classrooms', icon: Building2 },
    { to: '/cameras', label: 'Cameras', icon: Camera },
    { to: '/subjects', label: 'Subjects', icon: BookOpen },
    { to: '/sessions', label: 'Class Sessions', icon: Calendar },
    { to: '/live-attendance', label: 'Live Attendance', icon: Radio },
    { to: '/attendance-history', label: 'Attendance History', icon: History },
    { to: '/reports', label: 'CSV Reports', icon: FileSpreadsheet },
    { to: '/settings', label: 'Settings', icon: Settings },
  ];

  return (
    <aside style={{ width: '260px', background: '#1e293b', borderRight: '1px solid #334155', minHeight: '100vh', display: 'flex', flexDirection: 'column', padding: '20px 16px' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '32px', paddingLeft: '8px' }}>
        <div style={{ background: 'linear-gradient(135deg, #38bdf8, #818cf8)', width: '36px', height: '36px', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <Radio size={20} color="#ffffff" />
        </div>
        <div>
          <h2 style={{ fontSize: '1rem', fontWeight: 700, color: '#f8fafc' }}>Smart Classroom</h2>
          <p style={{ fontSize: '0.75rem', color: '#94a3b8' }}>AI Attendance System</p>
        </div>
      </div>

      <nav style={{ display: 'flex', flexDirection: 'column', gap: '4px', flex: 1 }}>
        {links.map((link) => {
          const Icon = link.icon;
          return (
            <NavLink
              key={link.to}
              to={link.to}
              style={({ isActive }) => ({
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                padding: '10px 14px',
                borderRadius: '8px',
                fontSize: '0.875rem',
                fontWeight: 500,
                color: isActive ? '#38bdf8' : '#94a3b8',
                background: isActive ? 'rgba(56, 189, 248, 0.12)' : 'transparent',
                transition: 'all 0.2s ease',
              })}
            >
              <Icon size={18} />
              <span>{link.label}</span>
            </NavLink>
          );
        })}
      </nav>

      <div style={{ padding: '12px', background: 'rgba(51, 65, 85, 0.4)', borderRadius: '8px', display: 'flex', alignItems: 'center', gap: '10px' }}>
        <ShieldAlert size={18} color="#34d399" />
        <div>
          <p style={{ fontSize: '0.75rem', fontWeight: 600, color: '#f8fafc' }}>{user?.role || 'TEACHER'}</p>
          <p style={{ fontSize: '0.7rem', color: '#94a3b8', overflow: 'hidden', textOverflow: 'ellipsis', maxWidth: '160px' }}>{user?.email}</p>
        </div>
      </div>
    </aside>
  );
};
