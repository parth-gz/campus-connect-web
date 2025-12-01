# EventHub - AI-Powered College Event Management System

A comprehensive, modern React-based frontend for managing college events, facilities, enrollments, and payments with AI assistance.

## 🚀 Features

### Authentication & Role-Based Access
- **Multi-role support**: Student, Faculty, Committee
- JWT-based authentication
- Protected routes with role-based UI rendering

### Student Features
- Browse and search events with advanced filters
- Enroll in events with approval workflow
- Track enrollment status (pending/approved/rejected)
- View event details and payment information
- AI chatbot assistance

### Faculty & Committee Features
- Create, edit, and delete events
- Event form with image upload support
- Manage enrollments (approve/reject requests)
- View event statistics and analytics
- Generate and export reports

### Facilities Management
- Browse available facilities
- Request facility bookings
- View booking calendar
- Approval workflow for bookings

### Payments
- Multiple payment gateway support (Stripe/PayPal placeholders)
- Payment history tracking
- Transaction status monitoring
- Payment success/failure handling

### Reports & Analytics
- Interactive charts (Recharts)
- Event statistics dashboard
- AI-generated insights
- Export reports (PDF/DOC/TXT)
- Enrollment trends visualization

### AI Chatbot
- Floating widget interface
- Context-aware assistance
- Message history
- Suggested prompts
- Real-time streaming responses

## 🛠 Tech Stack

- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui + Radix UI
- **Routing**: React Router v6
- **State Management**: React Query + Context API
- **Forms**: React Hook Form + Zod validation
- **API**: Axios with interceptors
- **Animations**: Framer Motion
- **Charts**: Recharts
- **Icons**: Lucide React

## 📁 Folder Structure

```
src/
├── api/
│   ├── client.ts          # Axios client with interceptors
│   └── services.ts        # API service methods
├── components/
│   ├── auth/              # Login & Signup forms
│   ├── chatbot/           # AI Chatbot widget
│   ├── events/            # Event cards, filters, modals
│   ├── layout/            # Dashboard layout
│   ├── ui/                # shadcn/ui components
│   └── ProtectedRoute.tsx # Route protection
├── context/
│   └── AuthContext.tsx    # Authentication context
├── hooks/                 # Custom React hooks
├── pages/
│   ├── auth/              # Login & Signup pages
│   ├── dashboard/         # Student & Faculty dashboards
│   ├── Dashboard.tsx      # Role-based dashboard router
│   ├── Facilities.tsx     # Facilities management
│   ├── Payments.tsx       # Payment history
│   ├── Reports.tsx        # Analytics & reports
│   ├── Notifications.tsx  # Notification center
│   └── Unauthorized.tsx   # 403 error page
├── types/
│   └── index.ts           # TypeScript type definitions
└── utils/                 # Utility functions
```

## 🎨 Design System

The project uses a professional, modern design system with:

- **Primary Color**: Deep blue (#1366D1) - Trust and professionalism
- **Secondary Color**: Teal (#3FBBCE) - Energy and innovation
- **Accent Color**: Orange (#FF8800) - Call-to-action
- **Success/Warning/Destructive**: Semantic colors
- **Dark Mode**: Full support with theme toggle

### Design Features
- Gradient backgrounds
- Smooth animations
- Card-based layouts
- Responsive design (mobile-first)
- Consistent spacing and typography
- Shadow depth system

## 🔐 Authentication Flow

1. User visits the app
2. Redirected to login if not authenticated
3. Login with email/password
4. JWT token stored in localStorage
5. Role-based dashboard rendering
6. Protected routes enforce authentication

## 🌐 API Integration

The frontend connects to a Flask backend with MySQL database. All API calls go through:

### API Client (`src/api/client.ts`)
- Automatic JWT token injection
- Global error handling
- Request/response interceptors
- Toast notifications for errors

### API Services (`src/api/services.ts`)
- Organized by feature (auth, events, enrollments, etc.)
- Type-safe with TypeScript interfaces
- Consistent response handling

## 📱 Responsive Design

- Mobile: < 768px
- Tablet: 768px - 1024px
- Desktop: > 1024px

All components are fully responsive with:
- Collapsible sidebar on mobile
- Grid layouts that adapt to screen size
- Touch-friendly buttons and inputs

## 🎯 Key Components

### Event Card
Displays event information with:
- Image/placeholder
- Status badge
- Event details (date, venue, capacity, price)
- Action buttons (view details, enroll)
- Hover effects

### Dashboard Layout
- Responsive sidebar with navigation
- Top bar with user menu
- Theme toggle (light/dark)
- Role-based menu items

### AI Chatbot
- Floating button (bottom-right)
- Slide-up chat window
- Message history
- Streaming responses
- Suggested prompts

## 🔧 Environment Variables

Create a `.env` file:

```env
VITE_API_BASE_URL=http://localhost:5000/api
```

## 🚀 Getting Started

1. **Install dependencies**
```bash
npm install
```

2. **Set up environment**
```bash
cp .env.example .env
# Edit .env with your backend URL
```

3. **Start development server**
```bash
npm run dev
```

4. **Build for production**
```bash
npm run build
```

## 🎨 Customization

### Adding New Routes
1. Create page component in `src/pages/`
2. Add route in `src/App.tsx`
3. Add navigation item in `DashboardLayout.tsx`

### Adding API Endpoints
1. Define types in `src/types/index.ts`
2. Add service method in `src/api/services.ts`
3. Use in component with error handling

### Customizing Theme
Edit `src/index.css` for color variables:
```css
:root {
  --primary: 214 95% 36%;
  --secondary: 195 85% 55%;
  /* etc. */
}
```

## 🧪 Testing

The app is designed to work with dummy data. The backend should return data matching the TypeScript interfaces in `src/types/index.ts`.

## 📊 Database Schema Alignment

The frontend types match the MySQL schema exactly:
- `User` → users table
- `Event` → events table
- `Enrollment` → enrollments table
- `Facility` → facilities table
- `Payment` → payments table
- etc.

## 🎯 Best Practices

1. **Type Safety**: All API responses are typed
2. **Error Handling**: Global + local error handling
3. **Loading States**: Every async operation has loading UI
4. **Accessibility**: ARIA labels, keyboard navigation
5. **Performance**: Lazy loading, code splitting, optimized images
6. **Security**: No sensitive data in localStorage (only JWT)

## 🐛 Known Limitations

- Image uploads are client-side only (requires backend implementation)
- AI chatbot requires backend /api/chat endpoint
- Report generation needs backend processing
- Payment gateways are placeholders (needs integration)

## 📝 Future Enhancements

- [ ] Calendar view for events
- [ ] Push notifications
- [ ] Email notifications
- [ ] Advanced search with elasticsearch
- [ ] Social sharing
- [ ] Event QR codes
- [ ] Live event updates
- [ ] Video conferencing integration

## 🤝 Contributing

This is a production-ready frontend that works standalone or with the Flask backend. All components are fully functional and styled according to modern design principles.

## 📄 License

This project is part of an AI-Powered College Event Management System.
