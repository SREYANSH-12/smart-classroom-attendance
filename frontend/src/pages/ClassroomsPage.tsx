import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Building2, Plus, Camera, Eye } from 'lucide-react';
import { apiFetch } from '../api/client';
import { Classroom } from '../types';
import { useAuth } from '../context/AuthContext';

export const ClassroomsPage: React.FC = () => {
  const [classrooms, setClassrooms] = useState<Classroom[]>([]);
  const [filterType, setFilterType] = useState<string>('ALL');
  const [isLoading, setIsLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);

  const [name, setName] = useState('');
  const [type, setType] = useState<'THEORY' | 'LABORATORY'>('THEORY');
  const [length, setLength] = useState(12);
  const [width, setWidth] = useState(10);
  const [height, setHeight] = useState(3.5);
  const [rows, setRows] = useState(8);
  const [seats, setSeats] = useState(64);
  const { user } = useAuth();

  const fetchClassrooms = async () => {
    try {
      const data = await apiFetch<Classroom[]>('/classrooms');
      setClassrooms(data);
    } catch (err) {
      console.error('Failed to load classrooms:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchClassrooms();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch('/classrooms', {
        method: 'POST',
        body: JSON.stringify({
          name,
          classroom_type: type,
          length_meters: Number(length),
          width_meters: Number(width),
          height_meters: Number(height),
          number_of_rows: Number(rows),
          total_seats: Number(seats),
        }),
      });
      setShowModal(false);
      fetchClassrooms();
    } catch (err: any) {
      alert(`Error: ${err.message}`);
    }
  };

  const filtered = classrooms.filter((c) => filterType === 'ALL' || c.classroom_type === filterType);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', gap: '8px' }}>
          {['ALL', 'THEORY', 'LABORATORY'].map((t) => (
            <button
              key={t}
              onClick={() => setFilterType(t)}
              style={{
                padding: '6px 14px',
                borderRadius: '6px',
                fontSize: '0.85rem',
                fontWeight: 500,
                background: filterType === t ? '#38bdf8' : '#1e293b',
                color: filterType === t ? '#0f172a' : '#94a3b8',
                border: '1px solid #334155',
              }}
            >
              {t}
            </button>
          ))}
        </div>

        {(user?.role === 'ADMIN' || user?.role === 'SUPER_ADMIN') && (
          <button onClick={() => setShowModal(true)} className="glass-button" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <Plus size={16} /> Add Classroom
          </button>
        )}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '20px' }}>
        {isLoading ? (
          <div style={{ color: '#94a3b8' }}>Loading classrooms...</div>
        ) : filtered.map((room) => (
          <div key={room.id} className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <div>
                <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: '#f8fafc' }}>{room.name}</h3>
                <span className={`badge ${room.classroom_type === 'THEORY' ? 'badge-blue' : 'badge-amber'}`} style={{ marginTop: '6px' }}>
                  {room.classroom_type}
                </span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '4px', color: '#34d399', fontSize: '0.85rem' }}>
                <Camera size={16} /> {room.camera_count || 0} Cameras
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', background: 'rgba(15, 23, 42, 0.6)', padding: '12px', borderRadius: '8px', fontSize: '0.8rem' }}>
              <div><span style={{ color: '#94a3b8' }}>Dimensions:</span> <strong style={{ color: '#f8fafc' }}>{room.length_meters}m × {room.width_meters}m × {room.height_meters}m</strong></div>
              <div><span style={{ color: '#94a3b8' }}>Seating Rows:</span> <strong style={{ color: '#f8fafc' }}>{room.number_of_rows} Rows</strong></div>
              <div><span style={{ color: '#94a3b8' }}>Total Capacity:</span> <strong style={{ color: '#38bdf8' }}>{room.total_seats} Seats</strong></div>
            </div>

            <Link to={`/classrooms/${room.id}`} style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px', padding: '8px', background: '#334155', borderRadius: '6px', color: '#f8fafc', fontSize: '0.85rem', fontWeight: 500 }}>
              <Eye size={16} /> View Layout & Camera Coverage
            </Link>
          </div>
        ))}
      </div>

      {showModal && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.7)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100 }}>
          <div className="glass-panel" style={{ width: '420px', padding: '24px' }}>
            <h3 style={{ fontSize: '1.2rem', fontWeight: 600, color: '#f8fafc', marginBottom: '16px' }}>Add Classroom</h3>
            <form onSubmit={handleCreate} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <input type="text" required placeholder="Classroom Name" value={name} onChange={(e) => setName(e.target.value)} style={{ padding: '8px', background: '#0f172a', border: '1px solid #334155', color: '#fff', borderRadius: '6px' }} />
              <select value={type} onChange={(e) => setType(e.target.value as any)} style={{ padding: '8px', background: '#0f172a', border: '1px solid #334155', color: '#fff', borderRadius: '6px' }}>
                <option value="THEORY">THEORY</option>
                <option value="LABORATORY">LABORATORY</option>
              </select>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '8px' }}>
                <input type="number" placeholder="Length (m)" value={length} onChange={(e) => setLength(Number(e.target.value))} style={{ padding: '8px', background: '#0f172a', border: '1px solid #334155', color: '#fff', borderRadius: '6px' }} />
                <input type="number" placeholder="Width (m)" value={width} onChange={(e) => setWidth(Number(e.target.value))} style={{ padding: '8px', background: '#0f172a', border: '1px solid #334155', color: '#fff', borderRadius: '6px' }} />
                <input type="number" placeholder="Height (m)" value={height} onChange={(e) => setHeight(Number(e.target.value))} style={{ padding: '8px', background: '#0f172a', border: '1px solid #334155', color: '#fff', borderRadius: '6px' }} />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                <input type="number" placeholder="Rows" value={rows} onChange={(e) => setRows(Number(e.target.value))} style={{ padding: '8px', background: '#0f172a', border: '1px solid #334155', color: '#fff', borderRadius: '6px' }} />
                <input type="number" placeholder="Seats" value={seats} onChange={(e) => setSeats(Number(e.target.value))} style={{ padding: '8px', background: '#0f172a', border: '1px solid #334155', color: '#fff', borderRadius: '6px' }} />
              </div>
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
