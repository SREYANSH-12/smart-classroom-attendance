export type UserRole = 'SUPER_ADMIN' | 'ADMIN' | 'TEACHER';

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
}

export interface Student {
  id: string;
  student_roll_number: string;
  first_name: string;
  last_name: string;
  email: string;
  department: string;
  batch_year: string;
  biometric_consent_given: boolean;
  is_enrolled: boolean;
  enrollment_status: 'NOT_ENROLLED' | 'IN_PROGRESS' | 'ENROLLED';
  is_active: boolean;
}

export interface Classroom {
  id: string;
  name: string;
  classroom_type: 'THEORY' | 'LABORATORY';
  length_meters: number;
  width_meters: number;
  height_meters: number;
  number_of_rows: number;
  total_seats: number;
  camera_count?: number;
}

export interface Camera {
  id: string;
  classroom_id: string;
  name: string;
  rtsp_url: string;
  position_x: number;
  position_y: number;
  position_z: number;
  orientation_pitch: number;
  orientation_yaw: number;
  fov_degrees: number;
  is_active: boolean;
}

export interface CameraHealth {
  camera_id: string;
  name: string;
  is_active: boolean;
  status: 'ONLINE' | 'OFFLINE';
  fps: number;
  latency_ms: number;
  frame_drop_rate: number;
}

export interface Subject {
  id: string;
  code: string;
  name: string;
  department: string;
  credits: number;
}

export interface ClassSession {
  id: string;
  subject_id: string;
  classroom_id: string;
  teacher_id: string;
  session_date: string;
  start_time: string;
  end_time: string;
  status: 'SCHEDULED' | 'IN_PROGRESS' | 'COMPLETED' | 'CANCELLED';
  subject_name?: string;
  subject_code?: string;
  classroom_name?: string;
  teacher_name?: string;
}

export interface AttendanceRecord {
  id: string;
  student_id: string;
  session_id: string;
  subject_id: string;
  classroom_id: string;
  timestamp: string;
  status: 'PRESENT' | 'LATE' | 'ABSENT';
  recognition_confidence: number;
  verification_method: 'FACE_RECOGNITION' | 'MANUAL_OVERRIDE';
}

export interface DashboardStats {
  total_students: number;
  enrolled_students: number;
  today_attendance_count: number;
  present_count: number;
  absent_count: number;
  active_class_sessions: number;
  total_classrooms: number;
}

export interface ProcessFrameResponse {
  success: boolean;
  student_id?: string;
  attendance_marked: boolean;
  confidence: number;
  liveness_status: string;
  tracker_state: string;
  message: string;
}
