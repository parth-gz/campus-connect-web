import { SignupForm } from '@/components/auth/SignupForm';
import { motion } from 'framer-motion';

const Signup = () => {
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
          <h1 className="mb-6 text-5xl font-bold">Join EventHub</h1>
          <p className="mb-8 text-xl opacity-90">
            Create your account and start managing events today
          </p>
          <div className="space-y-4">
            <div className="flex items-start gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-white/20">
                1
              </div>
              <div>
                <h3 className="font-semibold">Choose Your Role</h3>
                <p className="text-sm opacity-75">Student, Faculty, or Committee member</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-white/20">
                2
              </div>
              <div>
                <h3 className="font-semibold">Set Up Profile</h3>
                <p className="text-sm opacity-75">Add your details and preferences</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-white/20">
                3
              </div>
              <div>
                <h3 className="font-semibold">Start Managing</h3>
                <p className="text-sm opacity-75">Discover, organize, and participate in events</p>
              </div>
            </div>
          </div>
        </div>
      </motion.div>

      {/* Right Side - Signup Form */}
      <div className="flex w-full items-center justify-center p-6 lg:w-1/2">
        <motion.div
          className="w-full max-w-md"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          <SignupForm />
        </motion.div>
      </div>
    </div>
  );
};

export default Signup;
