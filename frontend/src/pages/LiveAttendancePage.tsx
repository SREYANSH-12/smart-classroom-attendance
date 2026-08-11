import React, { useEffect, useState } from 'react';
import { Radio, CheckCircle, AlertTriangle, ShieldCheck, UserCheck } from 'lucide-react';
import { apiFetch } from '../api/client';
import { ClassSession, ProcessFrameResponse } from '../types';

export const LiveAttendancePage: React.FC = () => {
  const [activeSessions, setActiveSessions] = useState<ClassSession[]>([]);
  const [selectedSessionId, setSelectedSessionId] = useState<string>('');
  const [events, setEvents] = useState<ProcessFrameResponse[]>([]);
  const [presentCount, setPresentCount] = useState<number>(0);
  const [wsConnected, setWsConnected] = useState<boolean>(false);

  useEffect(() => {
    const fetchActiveSessions = async () => {
      try {
        const data = await apiFetch<ClassSession[]>('/sessions?status=IN_PROGRESS');
        setActiveSessions(data);
        if (data.length > 0) {
          setSelectedSessionId(data[0].id);
        }
      } catch (err) {
        console.error('Failed to load active sessions:', err);
      }
    };
    fetchActiveSessions();
  }, []);

  useEffect(() => {
    if (!selectedSessionId) return;

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/api/v1/attendance/ws/${selectedSessionId}`;

    const ws = new WebSocket(wsUrl);

    ws.onopen = () => setWsConnected(true);
    ws.onclose = () => setWsConnected(false);
    ws.onmessage = (event) => {
      try {
        const payload: ProcessFrameResponse = JSON.parse(event.data);
        setEvents((prev) => [payload, ...prev.slice(0, 19)]);
        if (payload.attendance_marked) {
          setPresentCount((prev) => prev + 1);
        }
      } catch {}
    };

    return () => ws.close();
  }, [selectedSessionId]);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="glass-panel" style={{ padding: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: '#f8fafc', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Radio size={20} color={wsConnected ? '#34d399' : '#fb7185'} /> Real-Time Live Attendance Stream
          </h3>
          <p style={{ fontSize: '0.85rem', color: '#94a3b8', marginTop: '4px' }}>
            Broadcasting 512-D similarity search events & multi-frame confirmation via WebSocket.
          </p>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <select
            value={selectedSessionId}
            onChange={(e) => setSelectedSessionId(e.target.value)}
            style={{ background: '#0f172a', border: '1px solid #334155', color: '#f8fafc', padding: '8px 14px', borderRadius: '8px', fontSize: '0.875rem' }}
          >
            {activeSessions.length === 0 ? (
              <option value="">No Active In-Progress Sessions</option>
            ) : (
              activeSessions.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.subject_name || 'Class'} ({s.classroom_name})
                </option>
              ))
            )}
          </select>

          <div style={{ background: 'rgba(52, 211, 153, 0.15)', border: '1px solid rgba(52, 211, 153, 0.3)', padding: '8px 16px', borderRadius: '8px', color: '#34d399', fontWeight: 700 }}>
            Present: {presentCount}
          </div>
        </div>
      </div>

      <div className="glass-panel" style={{ padding: '24px' }}>
        <h4 style={{ fontSize: '1rem', fontWeight: 600, color: '#f8fafc', marginBottom: '16px' }}>Live Recognition & Multi-Frame Events Feed</h4>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {events.length === 0 ? (
            <p style={{ color: '#94a3b8', fontStyle: 'italic', textAlign: 'center', padding: '32px' }}>
              Awaiting video frame detection events from classroom cameras...
            </p>
          ) : (
            events.map((evt, idx) => (
              <div
                key={idx}
                style={{
                  background: evt.attendance_marked ? 'rgba(52, 211, 153, 0.1)' : 'rgba(30, 41, 59, 0.6)',
                  border: `1px solid ${evt.attendance_marked ? 'rgba(52, 211, 153, 0.4)' : '#334155'}`,
                  borderRadius: '8px',
                  padding: '16px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                }}
              >
                <div>
                  <p style={{ fontSize: '0.9rem', fontWeight: 600, color: '#f8fafc' }}>
                    {evt.student_id ? `Recognized Student UUID: ${evt.student_id}` : 'Unrecognized / Low Confidence'}
                  </p>
                  <p style={{ fontSize: '0.8rem', color: '#94a3b8', marginTop: '2px' }}>
                    {evt.message} | Confidence: {(evt.confidence * 100).toFixed(1)}% | Liveness: {evt.liveness_status}
                  </p>
                </div>
                {evt.attendance_marked ? (
                  <span className="badge badge-emerald"><CheckCircle size={14} /> Attendance Marked</span>
                ) : (
                  <span className="badge badge-blue">{evt.tracker_state}</span>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};
