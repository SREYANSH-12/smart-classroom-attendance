import React, { useState } from 'react';
import { FileSpreadsheet, Download } from 'lucide-react';

export const ReportsPage: React.FC = () => {
  const [dateStr, setDateStr] = useState(new Date().toISOString().split('T')[0]);

  const downloadReport = (endpoint: string, filename: string) => {
    const token = localStorage.getItem('access_token');
    fetch(`/api/v1${endpoint}`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => res.blob())
      .then((blob) => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        a.click();
      })
      .catch((err) => alert(`Failed to download report: ${err.message}`));
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '20px' }}>
        <div className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div style={{ width: '40px', height: '40px', borderRadius: '10px', background: 'rgba(52, 211, 153, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <FileSpreadsheet size={20} color="#34d399" />
            </div>
            <div>
              <h4 style={{ fontSize: '1rem', fontWeight: 600, color: '#f8fafc' }}>Daily Attendance CSV Report</h4>
              <p style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Export full daily log across all sessions</p>
            </div>
          </div>
          <input
            type="date"
            value={dateStr}
            onChange={(e) => setDateStr(e.target.value)}
            style={{ background: '#0f172a', border: '1px solid #334155', color: '#f8fafc', padding: '8px 12px', borderRadius: '6px', fontSize: '0.875rem' }}
          />
          <button
            onClick={() => downloadReport(`/reports/daily?target_date=${dateStr}`, `daily_attendance_${dateStr}.csv`)}
            className="glass-button"
            style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px' }}
          >
            <Download size={16} /> Export Daily CSV
          </button>
        </div>
      </div>
    </div>
  );
};
