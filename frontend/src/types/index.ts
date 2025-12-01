export type UserRole = 'student' | 'faculty' | 'committee';

export type EventStatus = 'draft' | 'published' | 'cancelled';

export type EnrollmentStatus = 'pending' | 'approved' | 'rejected' | 'cancelled';

export type PaymentStatus = 'unpaid' | 'paid';

export type FacilityBookingStatus = 'pending' | 'approved' | 'rejected' | 'cancelled';

export type ReportType = 'attendance' | 'finance' | 'feedback' | 'custom';

export type PaymentGatewayStatus = 'initiated' | 'success' | 'failed' | 'refunded';

export interface User {
  id: number;
  name: string;
  email: string;
  role: UserRole;
  dept?: string;
  created_at: string;
}

export interface Profile {
  id: number;
  user_id: number;
  phone?: string;
  roll_no?: string;
  avatar_url?: string;
  bio?: string;
}

export interface Event {
  id: number;
  title: string;
  description?: string;
  start_datetime: string;
  end_datetime: string;
  venue?: string;
  capacity?: number;
  price: number;
  status: EventStatus;
  image_url?: string;
  created_by: number;
  created_at: string;
  creator?: User;
}

export interface Enrollment {
  id: number;
  event_id: number;
  user_id: number;
  applied_at: string;
  status: EnrollmentStatus;
  ticket_id?: string;
  payment_status: PaymentStatus;
  approved_by?: number;
  approval_note?: string;
  event?: Event;
  user?: User;
  approver?: User;
}

export interface Facility {
  id: number;
  name: string;
  description?: string;
  capacity?: number;
  location?: string;
  owner_id?: number;
  owner?: User;
}

export interface FacilityBooking {
  id: number;
  facility_id: number;
  user_id: number;
  event_id?: number;
  start_datetime: string;
  end_datetime: string;
  status: FacilityBookingStatus;
  created_at: string;
  facility?: Facility;
  user?: User;
  event?: Event;
}

export interface Report {
  id: number;
  event_id?: number;
  generated_by: number;
  report_type: ReportType;
  content?: string;
  created_at: string;
  event?: Event;
  generator?: User;
}

export interface Payment {
  id: number;
  enrollment_id: number;
  user_id: number;
  amount: number;
  gateway?: string;
  gateway_payment_id?: string;
  status: PaymentGatewayStatus;
  created_at: string;
  enrollment?: Enrollment;
  user?: User;
}

export interface Notification {
  id: number;
  user_id?: number;
  role?: UserRole | 'all';
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
  user?: User;
}

export interface AuthResponse {
  user: User;
  token: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface SignupRequest {
  name: string;
  email: string;
  password: string;
  role: UserRole;
  dept?: string;
}

export interface EventFormData {
  title: string;
  description?: string;
  start_datetime: string;
  end_datetime: string;
  venue?: string;
  capacity?: number;
  price: number;
  status: EventStatus;
  image_url?: string;
}

export interface FacilityFormData {
  name: string;
  description?: string;
  capacity?: number;
  location?: string;
}

export interface EnrollmentApproval {
  enrollment_id: number;
  status: EnrollmentStatus;
  approval_note?: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

export interface EventFilters {
  search?: string;
  category?: string;
  status?: EventStatus;
  minPrice?: number;
  maxPrice?: number;
  startDate?: string;
  endDate?: string;
}

export interface EventStatistics {
  total_events: number;
  total_enrollments: number;
  total_revenue: number;
  pending_approvals: number;
  event_breakdown: {
    status: EventStatus;
    count: number;
  }[];
  enrollment_trend: {
    date: string;
    count: number;
  }[];
}
