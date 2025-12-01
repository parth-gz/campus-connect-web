// -----------------------------
// USER
// -----------------------------
export interface User {
  id: number;
  name: string;
  email: string;
  role: 'student' | 'faculty' | 'committee';
  dept?: string;
}

// -----------------------------
// AUTH REQUESTS
// -----------------------------
export interface LoginRequest {
  email: string;
  password: string;
}

export interface SignupRequest {
  name: string;
  email: string;
  password: string;
  role: 'student' | 'faculty' | 'committee';
  dept?: string;
}

// -----------------------------
// AUTH RESPONSE (IMPORTANT)
// -----------------------------
export interface AuthResponse {
  access_token: string;  // backend returns this
  user: User;            // backend returns the full user
}

// -----------------------------
// EVENT TYPES
// -----------------------------
export interface Event {
  id: number;
  title: string;
  description: string;
  start_datetime: string;
  end_datetime: string;
  venue: string;
  capacity: number;
  price: number;
  status: 'draft' | 'published' | 'cancelled';
  image_url?: string | null;
}

export interface CreateEventRequest {
  title: string;
  description: string;
  start_datetime: string;
  end_datetime: string;
  venue: string;
  capacity: number;
  price: number;
  status: string;
  file?: File | null;
}

// -----------------------------
// ENROLLMENTS
// -----------------------------
export interface Enrollment {
  id: number;
  event_id: number;
  user_id?: number;
  status: 'pending' | 'approved' | 'rejected' | 'cancelled';
}

export interface CreateEnrollmentRequest {
  event_id: number;
}

// -----------------------------
// FACILITIES
// -----------------------------
export interface Facility {
  id: number;
  name: string;
  description?: string;
  capacity?: number;
  location?: string;
}

export interface FacilityBooking {
  id: number;
  facility_id: number;
  user_id?: number;
  start_datetime: string;
  end_datetime: string;
  status: 'pending' | 'approved' | 'rejected' | 'cancelled';
}

// -----------------------------
// NOTIFICATIONS
// -----------------------------
export interface AppNotification {
  id: number;
  title: string;
  message: string;
  is_read?: boolean;
}

// -----------------------------
// PAYMENTS
// -----------------------------
export interface Payment {
  id: number;
  enrollment_id: number;
  user_id?: number;
  amount: number;
  status: string;
}

// -----------------------------
// REPORTS
// -----------------------------
export interface Report {
  id: number;
  event_id?: number;
  type: string;
  content: string;
}
