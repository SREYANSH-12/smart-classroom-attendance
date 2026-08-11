import React, { useEffect, useState } from 'react';
import { History, Filter } from 'lucide-react';
import { apiFetch } from '../api/client';
import { AttendanceRecord } from '../types';

export const AttendanceHistoryPage: React.FC = () => {
  const [records, setRecords] = useState<AttendanceRecord[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const data = await apiFetch<AttendanceRecord[]>('/attendance/session/00000000-0000-0000-0000-000000000000');
        setRecords(data);
      } catch {
        setRecords([]);
      } finally {
        setIsLoading(false);
      }
    };
    fetchHistory();
  }, []);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="glass-panel" style={{ overflow: 'hidden' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
          <thead>
            <tr style={{ background: 'rgba(51, 65, 85, 0.5)', borderBottom: '1px solid #334155', color: '#94a3b8' }}>
              <th style={{ padding: '14px 20px' }}>Timestamp</th>
              <th style={{ padding: '14px 20px' }}>Student UUID</th>
              <th style={{ padding: '14px 20px' }}>Session UUID</th>
              <th style={{ padding: '14px 20px' }}>Status</th>
              <th style={{ padding: '14px 20px' }}>Confidence Score</th>
              <th style={{ padding: '14px 20px' }}>Verification Method</th>
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              <tr><td colSpan={6} style={{ padding: '24px', textAlign: 'center', color: '#94a3b8' }}>Loading attendance records...</td></tr>
            ) : records.length === 0 ? (
              <tr><td colSpan={6} style={{ padding: '24px', textAlign: 'center', color: '#94a3b8' }}>No attendance records found for query filter.</td></tr>
            ) : (
              records.map((r) => (
                <tr key={r.id} style={{ borderBottom: '1px solid #334155' }}>
                  <td style={{ padding: '14px 20px', color: '#94a3b8' }}>{new Date(r.timestamp).toLocaleString()}</td>
                  <td style={{ padding: '14px 20px', fontWeight: 600, color: '#38bdf8' }}>{r.student_id}</td>
                  <td style={{ padding: '14px 20px', color: '#cbd5e1' }}>{r.session_id}</td>
                  <td style={{ padding: '14px 20px' }}>
                    <span className="badge badge-emerald">{r.status}</span>
                  </td>
                  <td style={{ padding: '14px 20px', color: '#34d399', fontWeight: 600 }}>{(r.recognition_confidence * 100).toFixed(1)}%</td>
                  <td style={{ padding: '14px 20px', color: '#818cf8' }}>{r.verification_method}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
