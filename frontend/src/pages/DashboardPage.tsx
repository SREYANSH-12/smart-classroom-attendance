import React, { useEffect, useState } from 'react';
import { Users, UserCheck, CheckCircle, XCircle, Radio, Building2 } from 'lucide-react';
import { apiFetch } from '../api/client';
import { DashboardStats } from '../types';

export const DashboardPage: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await apiFetch<DashboardStats>('/dashboard/stats');
        setStats(data);
      } catch (err) {
        console.error('Failed to load dashboard stats:', err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchStats();
  }, []);

  if (isLoading) {
    return <div style={{ color: '#38bdf8' }}>Loading dashboard metrics...</div>;
  }

  const statCards = [
    { title: 'Total Students', value: stats?.total_students || 0, icon: Users, color: '#38bdf8' },
    { title: 'Enrolled Biometrics', value: stats?.enrolled_students || 0, icon: UserCheck, color: '#818cf8' },
    { title: "Today's Attendance", value: stats?.today_attendance_count || 0, icon: CheckCircle, color: '#34d399' },
    { title: 'Present Today', value: stats?.present_count || 0, icon: CheckCircle, color: '#34d399' },
    { title: 'Absent / Unmarked', value: stats?.absent_count || 0, icon: XCircle, color: '#fb7185' },
    { title: 'Active Class Sessions', value: stats?.active_class_sessions || 0, icon: Radio, color: '#fbbf24' },
    { title: 'Configured Classrooms', value: stats?.total_classrooms || 0, icon: Building2, color: '#38bdf8' },
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
      <div style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', display: 'grid', gap: '20px' }}>
        {statCards.map((card, idx) => {
          const Icon = card.icon;
          return (
            <div key={idx} className="glass-panel" style={{ padding: '20px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div>
                <p style={{ fontSize: '0.85rem', color: '#94a3b8', fontWeight: 500 }}>{card.title}</p>
                <h3 style={{ fontSize: '1.8rem', fontWeight: 700, color: '#f8fafc', marginTop: '4px' }}>{card.value}</h3>
              </div>
              <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: `${card.color}15`, border: `1px solid ${card.color}30`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <Icon size={24} color={card.color} />
              </div>
            </div>
          );
        })}
      </div>

      <div className="glass-panel" style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: '#f8fafc', marginBottom: '16px' }}>System Overview & Quick Actions</h3>
        <p style={{ fontSize: '0.9rem', color: '#94a3b8', lineHeight: 1.6 }}>
          Smart Classroom Attendance System is actively processing 512-D ArcFace vectors and multi-frame sliding window confirmation with FAISS indexing. Select <strong>Live Attendance</strong> from the sidebar to monitor active class sessions in real-time.
        </p>
      </div>
    </div>
  );
};
