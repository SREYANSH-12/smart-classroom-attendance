import React, { useState } from 'react';
import { ShieldCheck, UserCheck, Camera, CheckCircle2 } from 'lucide-react';
import { apiFetch } from '../api/client';

export const ConsentEnrollmentPage: React.FC = () => {
  const [studentId, setStudentId] = useState('');
  const [msg, setMsg] = useState<string | null>(null);
  const [activePoseIndex, setActivePoseIndex] = useState(0);

  const poses = ['FRONTAL', 'LOOK_LEFT', 'LOOK_RIGHT', 'TILT_UP', 'TILT_DOWN'];

  const handleGrantConsent = async () => {
    if (!studentId) return;
    try {
      await apiFetch(`/students/${studentId}/consent`, { method: 'POST' });
      setMsg('Biometric consent recorded successfully.');
    } catch (err: any) {
      setMsg(`Consent Error: ${err.message}`);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: '#f8fafc', marginBottom: '12px' }}>Student Biometric Consent & Multi-Pose Enrollment</h3>
        <p style={{ fontSize: '0.875rem', color: '#94a3b8', marginBottom: '20px' }}>
          Compliance with Privacy-by-Design requires explicit biometric consent before multi-pose face enrollment (5 poses: Frontal, Left, Right, Tilt Up, Tilt Down).
        </p>

        {msg && (
          <div style={{ background: 'rgba(56, 189, 248, 0.15)', border: '1px solid rgba(56, 189, 248, 0.3)', color: '#38bdf8', padding: '12px', borderRadius: '8px', marginBottom: '16px', fontSize: '0.85rem' }}>
            {msg}
          </div>
        )}

        <div style={{ display: 'flex', gap: '12px', maxWidth: '480px' }}>
          <input
            type="text"
            value={studentId}
            onChange={(e) => setStudentId(e.target.value)}
            placeholder="Enter Student UUID..."
            style={{ flex: 1, background: '#0f172a', border: '1px solid #334155', borderRadius: '8px', padding: '10px 14px', color: '#f8fafc', fontSize: '0.875rem' }}
          />
          <button onClick={handleGrantConsent} className="glass-button" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <ShieldCheck size={16} /> Record Consent
          </button>
        </div>
      </div>

      <div className="glass-panel" style={{ padding: '24px' }}>
        <h4 style={{ fontSize: '1rem', fontWeight: 600, color: '#f8fafc', marginBottom: '16px' }}>Multi-Pose Enrollment Workflow (5 Poses)</h4>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '16px' }}>
          {poses.map((pose, idx) => (
            <div
              key={pose}
              style={{
                background: idx === activePoseIndex ? 'rgba(56, 189, 248, 0.15)' : '#0f172a',
                border: `1px solid ${idx === activePoseIndex ? '#38bdf8' : '#334155'}`,
                borderRadius: '12px',
                padding: '20px',
                textAlign: 'center',
              }}
            >
              <div style={{ width: '40px', height: '40px', borderRadius: '50%', background: '#334155', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 12px auto' }}>
                <Camera size={20} color={idx === activePoseIndex ? '#38bdf8' : '#94a3b8'} />
              </div>
              <p style={{ fontSize: '0.85rem', fontWeight: 600, color: '#f8fafc' }}>Pose {idx + 1}</p>
              <p style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: '2px' }}>{pose}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
