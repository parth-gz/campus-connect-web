import { LoginForm } from '@/components/auth/LoginForm';
import { motion } from 'framer-motion';

const Login = () => {
  return (
    <div className="flex min-h-screen w-full">
      {/* Left Side - Branding */}
      <motion.div
        className="hidden lg:flex lg:w-1/2 flex-col justify-center p-12 gradient-hero text-white"
        initial={{ opacity: 0, x: -50 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="max-w-md">
          <h1 className="mb-6 text-5xl font-bold">EventHub</h1>
          <p className="mb-8 text-xl opacity-90">
            Your AI-Powered College Event Management System
          </p>
          <div className="space-y-4">
            <div className="flex items-start gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-white/20">
                ✓
              </div>
              <div>
                <h3 className="font-semibold">Smart Event Discovery</h3>
                <p className="text-sm opacity-75">Find and enroll in events effortlessly</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-white/20">
                ✓
              </div>
              <div>
                <h3 className="font-semibold">AI Assistant</h3>
                <p className="text-sm opacity-75">Get instant help with our intelligent chatbot</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-white/20">
                ✓
              </div>
              <div>
                <h3 className="font-semibold">Seamless Management</h3>
                <p className="text-sm opacity-75">Organize events, facilities, and payments in one place</p>
              </div>
            </div>
          </div>
        </div>
      </motion.div>

      {/* Right Side - Login Form */}
      <div className="flex w-full items-center justify-center p-6 lg:w-1/2">
        <motion.div
          className="w-full max-w-md"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          <LoginForm />
        </motion.div>
      </div>
    </div>
  );
};

export default Login;
