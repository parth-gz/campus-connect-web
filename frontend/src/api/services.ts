import { apiClient } from './client';
import type {
  AuthResponse,
  LoginRequest,
  SignupRequest,
  Event,
  EventFormData,
  Enrollment,
  EnrollmentApproval,
  Facility,
  FacilityFormData,
  FacilityBooking,
  Report,
  Payment,
  Notification,
  EventStatistics,
  ChatMessage,
  EventFilters,
} from '@/types';

// Authentication
export const authService = {
  login: (credentials: LoginRequest) =>
    apiClient.post<AuthResponse>('/auth/login', credentials),

  signup: (data: SignupRequest) =>
    apiClient.post<AuthResponse>('/auth/signup', data),

  logout: () =>
    apiClient.post('/auth/logout'),

  getCurrentUser: () =>
    apiClient.get<{ user: any }>('/auth/me'),
};

// Events
export const eventService = {
  getAll: (filters?: EventFilters) =>
    apiClient.get<{ events: Event[] }>('/events', { params: filters }),

  getById: (id: number) =>
    apiClient.get<{ event: Event }>(`/events/${id}`),

  create: (data: EventFormData) =>
    apiClient.post<{ event: Event }>('/events', data),

  update: (id: number, data: Partial<EventFormData>) =>
    apiClient.put<{ event: Event }>(`/events/${id}`, data),

  delete: (id: number) =>
    apiClient.delete(`/events/${id}`),

  uploadImage: (id: number, file: File) =>
    apiClient.upload<{ image_url: string }>(`/events/${id}/image`, file),

  getStatistics: (id?: number) =>
    apiClient.get<{ statistics: EventStatistics }>('/events/statistics', { params: { event_id: id } }),
};

// Enrollments
export const enrollmentService = {
  getAll: (filters?: { event_id?: number; user_id?: number; status?: string }) =>
    apiClient.get<{ enrollments: Enrollment[] }>('/enrollments', { params: filters }),

  getById: (id: number) =>
    apiClient.get<{ enrollment: Enrollment }>(`/enrollments/${id}`),

  create: (event_id: number) =>
    apiClient.post<{ enrollment: Enrollment }>('/enrollments', { event_id }),

  approve: (data: EnrollmentApproval) =>
    apiClient.post<{ enrollment: Enrollment }>('/enrollments/approve', data),

  cancel: (id: number) =>
    apiClient.post<{ enrollment: Enrollment }>(`/enrollments/${id}/cancel`),
};

// Facilities
export const facilityService = {
  getAll: () =>
    apiClient.get<{ facilities: Facility[] }>('/facilities'),

  getById: (id: number) =>
    apiClient.get<{ facility: Facility }>(`/facilities/${id}`),

  create: (data: FacilityFormData) =>
    apiClient.post<{ facility: Facility }>('/facilities', data),

  update: (id: number, data: Partial<FacilityFormData>) =>
    apiClient.put<{ facility: Facility }>(`/facilities/${id}`, data),

  delete: (id: number) =>
    apiClient.delete(`/facilities/${id}`),
};

// Facility Bookings
export const facilityBookingService = {
  getAll: (filters?: { facility_id?: number; status?: string }) =>
    apiClient.get<{ bookings: FacilityBooking[] }>('/facility-bookings', { params: filters }),

  getById: (id: number) =>
    apiClient.get<{ booking: FacilityBooking }>(`/facility-bookings/${id}`),

  create: (data: {
    facility_id: number;
    event_id?: number;
    start_datetime: string;
    end_datetime: string;
  }) =>
    apiClient.post<{ booking: FacilityBooking }>('/facility-bookings', data),

  approve: (id: number, approved: boolean) =>
    apiClient.post<{ booking: FacilityBooking }>(`/facility-bookings/${id}/approve`, { approved }),

  cancel: (id: number) =>
    apiClient.post<{ booking: FacilityBooking }>(`/facility-bookings/${id}/cancel`),
};

// Payments
export const paymentService = {
  getAll: (user_id?: number) =>
    apiClient.get<{ payments: Payment[] }>('/payments', { params: { user_id } }),

  getById: (id: number) =>
    apiClient.get<{ payment: Payment }>(`/payments/${id}`),

  initiate: (enrollment_id: number, gateway: string) =>
    apiClient.post<{ payment: Payment; gateway_url?: string }>('/payments/initiate', {
      enrollment_id,
      gateway,
    }),

  verify: (payment_id: number, gateway_payment_id: string) =>
    apiClient.post<{ payment: Payment }>('/payments/verify', {
      payment_id,
      gateway_payment_id,
    }),
};

// Reports
export const reportService = {
  getAll: (event_id?: number) =>
    apiClient.get<{ reports: Report[] }>('/reports', { params: { event_id } }),

  getById: (id: number) =>
    apiClient.get<{ report: Report }>(`/reports/${id}`),

  generate: (data: {
    event_id?: number;
    report_type: string;
  }) =>
    apiClient.post<{ report: Report }>('/reports/generate', data),

  export: (id: number, format: 'pdf' | 'doc' | 'txt') =>
    apiClient.get(`/reports/${id}/export`, {
      params: { format },
      responseType: 'blob',
    }),
};

// Notifications
export const notificationService = {
  getAll: () =>
    apiClient.get<{ notifications: Notification[] }>('/notifications'),

  markAsRead: (id: number) =>
    apiClient.post(`/notifications/${id}/read`),

  markAllAsRead: () =>
    apiClient.post('/notifications/read-all'),

  delete: (id: number) =>
    apiClient.delete(`/notifications/${id}`),
};

// AI Chat
export const chatService = {
  sendMessage: (message: string, history: ChatMessage[]) =>
    apiClient.post<{ response: string }>('/chat', { message, history }),
};

// Users (Admin)
export const userService = {
  getAll: (role?: string) =>
    apiClient.get<{ users: any[] }>('/users', { params: { role } }),

  getById: (id: number) =>
    apiClient.get<{ user: any }>(`/users/${id}`),

  updateRole: (id: number, role: string) =>
    apiClient.patch<{ user: any }>(`/users/${id}/role`, { role }),

  delete: (id: number) =>
    apiClient.delete(`/users/${id}`),
};
