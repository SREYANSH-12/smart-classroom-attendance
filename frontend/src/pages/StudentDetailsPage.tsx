import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, ShieldCheck, ShieldAlert, Trash2, UserCheck } from 'lucide-react';
import { apiFetch } from '../api/client';
import { Student } from '../types';

export const StudentDetailsPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [student, setStudent] = useState<Student | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [msg, setMsg] = useState<string | null>(null);

  useEffect(() => {
    const fetchStudent = async () => {
      try {
        const data = await apiFetch<Student>(`/students/${id}`);
        setStudent(data);
      } catch (err) {
        console.error('Failed to load student:', err);
      } finally {
        setIsLoading(false);
      }
    };
    if (id) fetchStudent();
  }, [id]);

  const handleToggleConsent = async (grant: boolean) => {
    if (!id) return;
    try {
      if (grant) {
        await apiFetch(`/students/${id}/consent`, { method: 'POST' });
        setMsg('Biometric consent granted.');
      } else {
        await apiFetch(`/students/${id}/consent`, { method: 'DELETE' });
        setMsg('Biometric consent revoked.');
      }
      const updated = await apiFetch<Student>(`/students/${id}`);
      setStudent(updated);
    } catch (err: any) {
      setMsg(`Error: ${err.message}`);
    }
  };

  const handleErasure = async () => {
    if (!id || !window.confirm('Are you sure you want to permanently erase all biometric data and FAISS index for this student?')) return;
    try {
      await apiFetch(`/students/${id}/biometrics`, { method: 'DELETE' });
      setMsg('Biometric data erased and purged from FAISS index.');
      const updated = await apiFetch<Student>(`/students/${id}`);
      setStudent(updated);
    } catch (err: any) {
      setMsg(`Error: ${err.message}`);
    }
  };

  if (isLoading) return <div style={{ color: '#38bdf8' }}>Loading student profile...</div>;
  if (!student) return <div style={{ color: '#fb7185' }}>Student not found.</div>;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <Link to="/students" style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', color: '#94a3b8', fontSize: '0.9rem' }}>
        <ArrowLeft size={16} /> Back to Students
      </Link>

      {msg && (
        <div style={{ background: 'rgba(56, 189, 248, 0.15)', border: '1px solid rgba(56, 189, 248, 0.3)', color: '#38bdf8', padding: '12px 16px', borderRadius: '8px', fontSize: '0.875rem' }}>
          {msg}
        </div>
      )}

      <div className="glass-panel" style={{ padding: '32px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '1px solid #334155', paddingBottom: '20px', marginBottom: '24px' }}>
          <div>
            <h2 style={{ fontSize: '1.5rem', fontWeight: 700, color: '#f8fafc' }}>{student.first_name} {student.last_name}</h2>
            <p style={{ fontSize: '0.9rem', color: '#38bdf8', marginTop: '4px' }}>Roll Number: {student.student_roll_number}</p>
          </div>
          <div style={{ display: 'flex', gap: '12px' }}>
            {student.biometric_consent_given ? (
              <button onClick={() => handleToggleConsent(false)} className="glass-button" style={{ background: 'rgba(251, 113, 133, 0.15)', borderColor: 'rgba(251, 113, 133, 0.3)', color: '#fb7185' }}>
                Revoke Consent
              </button>
            ) : (
              <button onClick={() => handleToggleConsent(true)} className="glass-button" style={{ background: 'rgba(52, 211, 153, 0.15)', borderColor: 'rgba(52, 211, 153, 0.3)', color: '#34d399' }}>
                Grant Consent
              </button>
            )}

            <button onClick={handleErasure} className="glass-button" style={{ background: 'rgba(239, 68, 68, 0.2)', borderColor: 'rgba(239, 68, 68, 0.5)', color: '#ef4444' }}>
              <Trash2 size={16} style={{ display: 'inline', marginRight: '6px' }} /> Right-to-Erasure
            </button>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '20px' }}>
          <div>
            <p style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Email Address</p>
            <p style={{ fontSize: '1rem', fontWeight: 500, color: '#f8fafc', marginTop: '4px' }}>{student.email}</p>
          </div>
          <div>
            <p style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Department</p>
            <p style={{ fontSize: '1rem', fontWeight: 500, color: '#f8fafc', marginTop: '4px' }}>{student.department}</p>
          </div>
          <div>
            <p style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Batch Year</p>
            <p style={{ fontSize: '1rem', fontWeight: 500, color: '#f8fafc', marginTop: '4px' }}>{student.batch_year}</p>
          </div>
          <div>
            <p style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Biometric Status</p>
            <div style={{ marginTop: '4px' }}>
              {student.biometric_consent_given ? (
                <span className="badge badge-emerald"><ShieldCheck size={12} /> Consent Granted</span>
              ) : (
                <span className="badge badge-rose"><ShieldAlert size={12} /> Consent Missing</span>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
