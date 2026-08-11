import React from 'react';
import { LogOut, User as UserIcon } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const Header: React.FC<{ title: string }> = ({ title }) => {
  const { user, logout } = useAuth();

  return (
    <header style={{ height: '64px', borderBottom: '1px solid #334155', background: 'rgba(30, 41, 59, 0.5)', backdropFilter: 'blur(8px)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 32px' }}>
      <h1 style={{ fontSize: '1.25rem', fontWeight: 600, color: '#f8fafc' }}>{title}</h1>

      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', background: '#334155', padding: '6px 12px', borderRadius: '20px' }}>
          <UserIcon size={16} color="#38bdf8" />
          <span style={{ fontSize: '0.85rem', fontWeight: 500, color: '#f8fafc' }}>{user?.full_name || 'User'}</span>
        </div>

        <button
          onClick={logout}
          style={{ background: 'rgba(251, 113, 133, 0.15)', border: '1px solid rgba(251, 113, 133, 0.3)', color: '#fb7185', padding: '6px 12px', borderRadius: '8px', display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.85rem', fontWeight: 500 }}
        >
          <LogOut size={16} />
          <span>Logout</span>
        </button>
      </div>
    </header>
  );
};
