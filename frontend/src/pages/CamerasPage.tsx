import React, { useEffect, useState } from 'react';
import { Camera, Activity, CheckCircle, XCircle } from 'lucide-react';
import { apiFetch } from '../api/client';
import { Camera as CameraType, CameraHealth } from '../types';

export const CamerasPage: React.FC = () => {
  const [cameras, setCameras] = useState<CameraType[]>([]);
  const [healthMap, setHealthMap] = useState<Record<string, CameraHealth>>({});
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchCameras = async () => {
      try {
        const data = await apiFetch<CameraType[]>('/cameras');
        setCameras(data);
        for (const cam of data) {
          try {
            const health = await apiFetch<CameraHealth>(`/cameras/${cam.id}/health`);
            setHealthMap((prev) => ({ ...prev, [cam.id]: health }));
          } catch {}
        }
      } catch (err) {
        console.error('Failed to load cameras:', err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchCameras();
  }, []);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '20px' }}>
        {isLoading ? (
          <div style={{ color: '#94a3b8' }}>Loading cameras...</div>
        ) : cameras.length === 0 ? (
          <div className="glass-panel" style={{ padding: '24px', color: '#94a3b8' }}>No cameras registered.</div>
        ) : (
          cameras.map((cam) => {
            const health = healthMap[cam.id];
            return (
              <div key={cam.id} className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <div style={{ width: '40px', height: '40px', borderRadius: '10px', background: 'rgba(56, 189, 248, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                      <Camera size={20} color="#38bdf8" />
                    </div>
                    <div>
                      <h4 style={{ fontSize: '1rem', fontWeight: 600, color: '#f8fafc' }}>{cam.name}</h4>
                      <p style={{ fontSize: '0.75rem', color: '#94a3b8' }}>FOV: {cam.fov_degrees}°</p>
                    </div>
                  </div>
                  {health?.status === 'ONLINE' ? (
                    <span className="badge badge-emerald"><CheckCircle size={12} /> ONLINE</span>
                  ) : (
                    <span className="badge badge-rose"><XCircle size={12} /> OFFLINE</span>
                  )}
                </div>

                <div style={{ background: '#0f172a', padding: '12px', borderRadius: '8px', fontSize: '0.8rem', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                  <div><span style={{ color: '#94a3b8' }}>Pos (x,y,z):</span> <strong style={{ color: '#f8fafc' }}>{cam.position_x}, {cam.position_y}, {cam.position_z}</strong></div>
                  <div><span style={{ color: '#94a3b8' }}>Pitch / Yaw:</span> <strong style={{ color: '#f8fafc' }}>{cam.orientation_pitch}° / {cam.orientation_yaw}°</strong></div>
                  <div><span style={{ color: '#94a3b8' }}>Frame Rate:</span> <strong style={{ color: '#34d399' }}>{health?.fps || 0} FPS</strong></div>
                  <div><span style={{ color: '#94a3b8' }}>Stream Latency:</span> <strong style={{ color: '#38bdf8' }}>{health?.latency_ms || 0} ms</strong></div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
};
