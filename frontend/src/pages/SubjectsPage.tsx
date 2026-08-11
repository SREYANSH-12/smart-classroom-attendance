import React, { useEffect, useState } from 'react';
import { BookOpen, Plus } from 'lucide-react';
import { apiFetch } from '../api/client';
import { Subject } from '../types';
import { useAuth } from '../context/AuthContext';

export const SubjectsPage: React.FC = () => {
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);

  const [code, setCode] = useState('');
  const [name, setName] = useState('');
  const [department, setDepartment] = useState('Computer Science');
  const [credits, setCredits] = useState(4);
  const { user } = useAuth();

  const fetchSubjects = async () => {
    try {
      const data = await apiFetch<Subject[]>('/subjects');
      setSubjects(data);
    } catch (err) {
      console.error('Failed to load subjects:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchSubjects();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch('/subjects', {
        method: 'POST',
        body: JSON.stringify({ code, name, department, credits: Number(credits) }),
      });
      setShowModal(false);
      fetchSubjects();
    } catch (err: any) {
      alert(`Error: ${err.message}`);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: '#f8fafc' }}>Subject Directory</h3>
        {(user?.role === 'ADMIN' || user?.role === 'SUPER_ADMIN') && (
          <button onClick={() => setShowModal(true)} className="glass-button" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <Plus size={16} /> Add Subject
          </button>
        )}
      </div>

      <div className="glass-panel" style={{ overflow: 'hidden' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
          <thead>
            <tr style={{ background: 'rgba(51, 65, 85, 0.5)', borderBottom: '1px solid #334155', color: '#94a3b8' }}>
              <th style={{ padding: '14px 20px' }}>Subject Code</th>
              <th style={{ padding: '14px 20px' }}>Subject Name</th>
              <th style={{ padding: '14px 20px' }}>Department</th>
              <th style={{ padding: '14px 20px' }}>Credits</th>
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              <tr><td colSpan={4} style={{ padding: '24px', textAlign: 'center', color: '#94a3b8' }}>Loading subjects...</td></tr>
            ) : subjects.map((s) => (
              <tr key={s.id} style={{ borderBottom: '1px solid #334155' }}>
                <td style={{ padding: '14px 20px', fontWeight: 600, color: '#38bdf8' }}>{s.code}</td>
                <td style={{ padding: '14px 20px', color: '#f8fafc' }}>{s.name}</td>
                <td style={{ padding: '14px 20px', color: '#94a3b8' }}>{s.department}</td>
                <td style={{ padding: '14px 20px', color: '#34d399', fontWeight: 600 }}>{s.credits} Credits</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {showModal && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.7)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100 }}>
          <div className="glass-panel" style={{ width: '420px', padding: '24px' }}>
            <h3 style={{ fontSize: '1.2rem', fontWeight: 600, color: '#f8fafc', marginBottom: '16px' }}>Add Subject</h3>
            <form onSubmit={handleCreate} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <input type="text" required placeholder="Subject Code (e.g. CS-301)" value={code} onChange={(e) => setCode(e.target.value)} style={{ padding: '8px', background: '#0f172a', border: '1px solid #334155', color: '#fff', borderRadius: '6px' }} />
              <input type="text" required placeholder="Subject Name" value={name} onChange={(e) => setName(e.target.value)} style={{ padding: '8px', background: '#0f172a', border: '1px solid #334155', color: '#fff', borderRadius: '6px' }} />
              <input type="text" required placeholder="Department" value={department} onChange={(e) => setDepartment(e.target.value)} style={{ padding: '8px', background: '#0f172a', border: '1px solid #334155', color: '#fff', borderRadius: '6px' }} />
              <input type="number" required placeholder="Credits" value={credits} onChange={(e) => setCredits(Number(e.target.value))} style={{ padding: '8px', background: '#0f172a', border: '1px solid #334155', color: '#fff', borderRadius: '6px' }} />
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px', marginTop: '12px' }}>
                <button type="button" onClick={() => setShowModal(false)} style={{ padding: '8px 16px', background: '#334155', color: '#fff', borderRadius: '6px' }}>Cancel</button>
                <button type="submit" className="glass-button">Save</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
