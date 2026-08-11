import React, { useEffect, useState } from 'react';
import { Calendar, Play, Square, Plus } from 'lucide-react';
import { apiFetch } from '../api/client';
import { ClassSession } from '../types';

export const SessionsPage: React.FC = () => {
  const [sessions, setSessions] = useState<ClassSession[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  const fetchSessions = async () => {
    try {
      const data = await apiFetch<ClassSession[]>('/sessions');
      setSessions(data);
    } catch (err) {
      console.error('Failed to load sessions:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchSessions();
  }, []);

  const handleStart = async (id: string) => {
    try {
      await apiFetch(`/sessions/${id}/start`, { method: 'POST' });
      fetchSessions();
    } catch (err: any) {
      alert(`Error: ${err.message}`);
    }
  };

  const handleEnd = async (id: string) => {
    try {
      await apiFetch(`/sessions/${id}/end`, { method: 'POST' });
      fetchSessions();
    } catch (err: any) {
      alert(`Error: ${err.message}`);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="glass-panel" style={{ overflow: 'hidden' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
          <thead>
            <tr style={{ background: 'rgba(51, 65, 85, 0.5)', borderBottom: '1px solid #334155', color: '#94a3b8' }}>
              <th style={{ padding: '14px 20px' }}>Session Date</th>
              <th style={{ padding: '14px 20px' }}>Time Interval</th>
              <th style={{ padding: '14px 20px' }}>Subject</th>
              <th style={{ padding: '14px 20px' }}>Classroom</th>
              <th style={{ padding: '14px 20px' }}>Teacher</th>
              <th style={{ padding: '14px 20px' }}>Status</th>
              <th style={{ padding: '14px 20px', textAlign: 'right' }}>Lifecycle Action</th>
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              <tr><td colSpan={7} style={{ padding: '24px', textAlign: 'center', color: '#94a3b8' }}>Loading class sessions...</td></tr>
            ) : sessions.length === 0 ? (
              <tr><td colSpan={7} style={{ padding: '24px', textAlign: 'center', color: '#94a3b8' }}>No scheduled class sessions found.</td></tr>
            ) : (
              sessions.map((s) => (
                <tr key={s.id} style={{ borderBottom: '1px solid #334155' }}>
                  <td style={{ padding: '14px 20px', fontWeight: 600, color: '#38bdf8' }}>{s.session_date}</td>
                  <td style={{ padding: '14px 20px', color: '#f8fafc' }}>{s.start_time} - {s.end_time}</td>
                  <td style={{ padding: '14px 20px', color: '#f8fafc' }}>{s.subject_name || 'Subject'} ({s.subject_code})</td>
                  <td style={{ padding: '14px 20px', color: '#94a3b8' }}>{s.classroom_name || 'Classroom'}</td>
                  <td style={{ padding: '14px 20px', color: '#cbd5e1' }}>{s.teacher_name || 'Teacher'}</td>
                  <td style={{ padding: '14px 20px' }}>
                    <span className={`badge ${s.status === 'IN_PROGRESS' ? 'badge-emerald' : s.status === 'COMPLETED' ? 'badge-blue' : 'badge-amber'}`}>
                      {s.status}
                    </span>
                  </td>
                  <td style={{ padding: '14px 20px', textAlign: 'right' }}>
                    {s.status === 'SCHEDULED' && (
                      <button onClick={() => handleStart(s.id)} className="glass-button" style={{ padding: '4px 10px', fontSize: '0.8rem', background: 'rgba(52, 211, 153, 0.15)', borderColor: 'rgba(52, 211, 153, 0.3)', color: '#34d399' }}>
                        <Play size={12} style={{ display: 'inline', marginRight: '4px' }} /> Start
                      </button>
                    )}
                    {s.status === 'IN_PROGRESS' && (
                      <button onClick={() => handleEnd(s.id)} className="glass-button" style={{ padding: '4px 10px', fontSize: '0.8rem', background: 'rgba(251, 113, 133, 0.15)', borderColor: 'rgba(251, 113, 133, 0.3)', color: '#fb7185' }}>
                        <Square size={12} style={{ display: 'inline', marginRight: '4px' }} /> End Session
                      </button>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
