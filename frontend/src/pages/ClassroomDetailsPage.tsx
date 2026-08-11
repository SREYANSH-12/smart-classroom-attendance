import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, Camera, Building2, Grid } from 'lucide-react';
import { apiFetch } from '../api/client';
import { Classroom, Camera as CameraType } from '../types';

export const ClassroomDetailsPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [classroom, setClassroom] = useState<Classroom | null>(null);
  const [cameras, setCameras] = useState<CameraType[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const room = await apiFetch<Classroom>(`/classrooms/${id}`);
        const cams = await apiFetch<CameraType[]>(`/cameras?classroom_id=${id}`);
        setClassroom(room);
        setCameras(cams);
      } catch (err) {
        console.error('Failed to load classroom details:', err);
      } finally {
        setIsLoading(false);
      }
    };
    if (id) fetchData();
  }, [id]);

  if (isLoading) return <div style={{ color: '#38bdf8' }}>Loading classroom details...</div>;
  if (!classroom) return <div style={{ color: '#fb7185' }}>Classroom not found.</div>;

  const seatsPerRow = Math.ceil(classroom.total_seats / classroom.number_of_rows);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <Link to="/classrooms" style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', color: '#94a3b8', fontSize: '0.9rem' }}>
        <ArrowLeft size={16} /> Back to Classrooms
      </Link>

      <div className="glass-panel" style={{ padding: '24px' }}>
        <h2 style={{ fontSize: '1.4rem', fontWeight: 700, color: '#f8fafc' }}>{classroom.name} Details</h2>
        <p style={{ fontSize: '0.875rem', color: '#94a3b8', marginTop: '4px' }}>
          {classroom.classroom_type} | {classroom.length_meters}m × {classroom.width_meters}m × {classroom.height_meters}m | {classroom.total_seats} Total Seats ({classroom.number_of_rows} Rows)
        </p>
      </div>

      <div className="glass-panel" style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: '#f8fafc', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Grid size={20} color="#38bdf8" /> 2D Seating Layout & Field-of-View Coverage Visualization
        </h3>

        <div style={{ background: '#0f172a', border: '1px solid #334155', borderRadius: '12px', padding: '24px', position: 'relative' }}>
          <div style={{ background: '#334155', color: '#94a3b8', textAlign: 'center', padding: '8px', borderRadius: '4px', marginBottom: '24px', fontSize: '0.8rem', letterSpacing: '2px', fontWeight: 600 }}>
            PODIUM / BLACKBOARD FRONT
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {Array.from({ length: classroom.number_of_rows }).map((_, rIdx) => (
              <div key={rIdx} style={{ display: 'flex', justifyContent: 'center', gap: '8px' }}>
                <span style={{ fontSize: '0.75rem', color: '#64748b', width: '40px', display: 'flex', alignItems: 'center' }}>Row {rIdx + 1}</span>
                {Array.from({ length: seatsPerRow }).map((_, sIdx) => {
                  const seatNum = rIdx * seatsPerRow + sIdx + 1;
                  if (seatNum > classroom.total_seats) return null;
                  return (
                    <div
                      key={sIdx}
                      style={{
                        width: '32px',
                        height: '32px',
                        borderRadius: '6px',
                        background: 'rgba(56, 189, 248, 0.1)',
                        border: '1px solid rgba(56, 189, 248, 0.3)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: '0.7rem',
                        color: '#38bdf8',
                      }}
                    >
                      {seatNum}
                    </div>
                  );
                })}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
