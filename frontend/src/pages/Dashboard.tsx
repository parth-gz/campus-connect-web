import { Navigate } from 'react-router-dom';
import { useAuth } from '@/context/AuthContext';
import StudentDashboard from './dashboard/StudentDashboard';
import FacultyDashboard from './dashboard/FacultyDashboard';

const Dashboard = () => {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/auth/login" replace />;
  }

  // Faculty and committee users see the same dashboard
  if (user.role === 'faculty' || user.role === 'committee') {
    return <FacultyDashboard />;
  }

  // Students see the student dashboard
  return <StudentDashboard />;
};

export default Dashboard;
