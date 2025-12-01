import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '@/context/AuthContext';
import { Button } from '@/components/ui/button';
import { Calendar, Sparkles, Users, BarChart3 } from 'lucide-react';
import { motion } from 'framer-motion';

const Index = () => {
  const { isAuthenticated, isLoading } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    // Redirect to dashboard if already authenticated
    if (isAuthenticated && !isLoading) {
      navigate('/dashboard');
    }
  }, [isAuthenticated, isLoading, navigate]);

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="flex min-h-screen flex-col">
      {/* Hero Section */}
      <section className="relative flex flex-1 items-center justify-center overflow-hidden gradient-hero text-white">
        <div className="absolute inset-0 opacity-10">
          <div className="absolute inset-0" style={{
            backgroundImage: 'radial-gradient(circle at 20% 50%, rgba(255,255,255,0.3) 0%, transparent 50%), radial-gradient(circle at 80% 50%, rgba(255,255,255,0.2) 0%, transparent 50%)',
          }} />
        </div>
        
        <div className="relative z-10 mx-auto max-w-6xl px-4 py-20 text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="mb-8"
          >
            <div className="mb-6 flex justify-center">
              <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-white/20 backdrop-blur-sm">
                <Calendar className="h-12 w-12" />
              </div>
            </div>
            <h1 className="mb-6 text-5xl font-bold leading-tight sm:text-6xl lg:text-7xl">
              AI-Powered<br />Event Management
            </h1>
            <p className="mx-auto mb-8 max-w-2xl text-xl opacity-90 sm:text-2xl">
              Transform your college events with intelligent automation, seamless coordination, and data-driven insights
            </p>
            <div className="flex flex-wrap justify-center gap-4">
              <Button
                size="lg"
                className="bg-white text-primary hover:bg-white/90"
                onClick={() => navigate('/auth/signup')}
              >
                Get Started
              </Button>
              <Button
                size="lg"
                variant="outline"
                className="border-white text-white hover:bg-white/10"
                onClick={() => navigate('/auth/login')}
              >
                Sign In
              </Button>
            </div>
          </motion.div>

          {/* Features */}
          <motion.div
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            className="grid gap-8 sm:grid-cols-2 lg:grid-cols-4"
          >
            <div className="rounded-xl bg-white/10 p-6 backdrop-blur-sm">
              <Sparkles className="mb-4 h-10 w-10" />
              <h3 className="mb-2 text-lg font-semibold">AI Assistant</h3>
              <p className="text-sm opacity-80">
                Get instant help with our intelligent chatbot
              </p>
            </div>
            <div className="rounded-xl bg-white/10 p-6 backdrop-blur-sm">
              <Calendar className="mb-4 h-10 w-10" />
              <h3 className="mb-2 text-lg font-semibold">Smart Scheduling</h3>
              <p className="text-sm opacity-80">
                Effortless event and facility management
              </p>
            </div>
            <div className="rounded-xl bg-white/10 p-6 backdrop-blur-sm">
              <Users className="mb-4 h-10 w-10" />
              <h3 className="mb-2 text-lg font-semibold">Easy Enrollment</h3>
              <p className="text-sm opacity-80">
                Streamlined registration and approvals
              </p>
            </div>
            <div className="rounded-xl bg-white/10 p-6 backdrop-blur-sm">
              <BarChart3 className="mb-4 h-10 w-10" />
              <h3 className="mb-2 text-lg font-semibold">Analytics</h3>
              <p className="text-sm opacity-80">
                Comprehensive reports and insights
              </p>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t bg-card py-6">
        <div className="mx-auto max-w-6xl px-4 text-center text-sm text-muted-foreground">
          <p>&copy; 2024 EventHub. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
};

export default Index;
