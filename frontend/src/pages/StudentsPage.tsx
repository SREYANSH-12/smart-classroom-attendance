import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Search, UserPlus, Eye, ShieldCheck, ShieldAlert } from 'lucide-react';
import { apiFetch } from '../api/client';
import { Student } from '../types';

export const StudentsPage: React.FC = () => {
  const [students, setStudents] = useState<Student[]>([]);
  const [search, setSearch] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchStudents = async () => {
      try {
        const data = await apiFetch<{ total: number; page: number; limit: number; items: Student[] }>('/students');
        setStudents(data.items);
      } catch (err) {
        console.error('Failed to load students:', err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchStudents();
  }, []);

  const filtered = students.filter(
    (s) =>
      s.student_roll_number.toLowerCase().includes(search.toLowerCase()) ||
      s.first_name.toLowerCase().includes(search.toLowerCase()) ||
      s.last_name.toLowerCase().includes(search.toLowerCase()) ||
      s.email.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ position: 'relative', width: '320px' }}>
          <Search size={18} color="#64748b" style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)' }} />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search student by roll, name, email..."
            style={{ width: '100%', background: '#1e293b', border: '1px solid #334155', borderRadius: '8px', padding: '10px 12px 10px 40px', color: '#f8fafc', fontSize: '0.875rem' }}
          />
        </div>
      </div>

      <div className="glass-panel" style={{ overflow: 'hidden' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
          <thead>
            <tr style={{ background: 'rgba(51, 65, 85, 0.5)', borderBottom: '1px solid #334155', color: '#94a3b8' }}>
              <th style={{ padding: '14px 20px' }}>Roll Number</th>
              <th style={{ padding: '14px 20px' }}>Full Name</th>
              <th style={{ padding: '14px 20px' }}>Email</th>
              <th style={{ padding: '14px 20px' }}>Department</th>
              <th style={{ padding: '14px 20px' }}>Biometric Consent</th>
              <th style={{ padding: '14px 20px' }}>Enrollment Status</th>
              <th style={{ padding: '14px 20px', textAlign: 'right' }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              <tr>
                <td colSpan={7} style={{ padding: '24px', textAlign: 'center', color: '#94a3b8' }}>Loading students...</td>
              </tr>
            ) : filtered.length === 0 ? (
              <tr>
                <td colSpan={7} style={{ padding: '24px', textAlign: 'center', color: '#94a3b8' }}>No students found.</td>
              </tr>
            ) : (
              filtered.map((s) => (
                <tr key={s.id} style={{ borderBottom: '1px solid #334155' }}>
                  <td style={{ padding: '14px 20px', fontWeight: 600, color: '#38bdf8' }}>{s.student_roll_number}</td>
                  <td style={{ padding: '14px 20px', color: '#f8fafc' }}>{s.first_name} {s.last_name}</td>
                  <td style={{ padding: '14px 20px', color: '#94a3b8' }}>{s.email}</td>
                  <td style={{ padding: '14px 20px', color: '#cbd5e1' }}>{s.department}</td>
                  <td style={{ padding: '14px 20px' }}>
                    {s.biometric_consent_given ? (
                      <span className="badge badge-emerald"><ShieldCheck size={12} /> Granted</span>
                    ) : (
                      <span className="badge badge-rose"><ShieldAlert size={12} /> Revoked</span>
                    )}
                  </td>
                  <td style={{ padding: '14px 20px' }}>
                    <span className={`badge ${s.enrollment_status === 'ENROLLED' ? 'badge-blue' : 'badge-amber'}`}>
                      {s.enrollment_status}
                    </span>
                  </td>
                  <td style={{ padding: '14px 20px', textAlign: 'right' }}>
                    <Link to={`/students/${s.id}`} style={{ color: '#38bdf8', display: 'inline-flex', alignItems: 'center', gap: '4px', fontSize: '0.85rem' }}>
                      <Eye size={16} /> Details
                    </Link>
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
