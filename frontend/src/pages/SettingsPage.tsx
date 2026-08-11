import React from 'react';
import { ShieldCheck, LogOut, Key } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const SettingsPage: React.FC = () => {
  const { user, logout } = useAuth();

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="glass-panel" style={{ padding: '32px' }}>
        <h3 style={{ fontSize: '1.2rem', fontWeight: 600, color: '#f8fafc', marginBottom: '20px' }}>Active User Account & RBAC Settings</h3>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '20px', marginBottom: '32px' }}>
          <div>
            <p style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Full Name</p>
            <p style={{ fontSize: '1rem', fontWeight: 500, color: '#f8fafc', marginTop: '4px' }}>{user?.full_name}</p>
          </div>
          <div>
            <p style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Email Address</p>
            <p style={{ fontSize: '1rem', fontWeight: 500, color: '#f8fafc', marginTop: '4px' }}>{user?.email}</p>
          </div>
          <div>
            <p style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Role Level</p>
            <p style={{ fontSize: '1rem', fontWeight: 600, color: '#38bdf8', marginTop: '4px' }}>{user?.role}</p>
          </div>
        </div>

        <button
          onClick={logout}
          className="glass-button"
          style={{ background: 'rgba(251, 113, 133, 0.15)', borderColor: 'rgba(251, 113, 133, 0.3)', color: '#fb7185', display: 'inline-flex', alignItems: 'center', gap: '8px' }}
        >
          <LogOut size={16} /> Terminate Active Session & Logout
        </button>
      </div>
    </div>
  );
};
