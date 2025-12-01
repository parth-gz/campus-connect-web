import { useState, useEffect } from 'react';
import { DashboardLayout } from '@/components/layout/DashboardLayout';
import { EventCard } from '@/components/events/EventCard';
import { EventFilters } from '@/components/events/EventFilters';
import { EventDetailsModal } from '@/components/events/EventDetailsModal';
import { ChatBot } from '@/components/chatbot/ChatBot';
import { Event, EventFilters as Filters } from '@/types';
import { eventService, enrollmentService } from '@/api/services';
import { toast } from 'sonner';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Calendar, Clock, CheckCircle } from 'lucide-react';
import { motion } from 'framer-motion';

const StudentDashboard = () => {
  const [events, setEvents] = useState<Event[]>([]);
  const [myEnrollments, setMyEnrollments] = useState<any[]>([]);
  const [selectedEvent, setSelectedEvent] = useState<Event | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [filters, setFilters] = useState<Filters>({});

  useEffect(() => {
    fetchEvents();
    fetchMyEnrollments();
  }, [filters]);

  const fetchEvents = async () => {
    try {
      setIsLoading(true);
      const response = await eventService.getAll(filters);
      setEvents(response.events || []);
    } catch (error) {
      toast.error('Failed to fetch events');
    } finally {
      setIsLoading(false);
    }
  };

  const fetchMyEnrollments = async () => {
    try {
      const response = await enrollmentService.getAll({});
      setMyEnrollments(response.enrollments || []);
    } catch (error) {
      console.error('Failed to fetch enrollments:', error);
    }
  };

  const handleEnroll = async (event: Event) => {
    try {
      await enrollmentService.create(event.id);
      toast.success('Enrollment request submitted!');
      setSelectedEvent(null);
      fetchMyEnrollments();
    } catch (error) {
      toast.error('Failed to enroll in event');
    }
  };

  const getEnrollmentStats = () => {
    const total = myEnrollments.length;
    const pending = myEnrollments.filter((e) => e.status === 'pending').length;
    const approved = myEnrollments.filter((e) => e.status === 'approved').length;
    return { total, pending, approved };
  };

  const stats = getEnrollmentStats();

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold">Student Dashboard</h1>
          <p className="text-muted-foreground">
            Discover and enroll in exciting campus events
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid gap-4 md:grid-cols-3">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
          >
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">My Enrollments</CardTitle>
                <Calendar className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.total}</div>
                <p className="text-xs text-muted-foreground">Total events enrolled</p>
              </CardContent>
            </Card>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Pending Approvals</CardTitle>
                <Clock className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.pending}</div>
                <p className="text-xs text-muted-foreground">Awaiting approval</p>
              </CardContent>
            </Card>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Approved Events</CardTitle>
                <CheckCircle className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.approved}</div>
                <p className="text-xs text-muted-foreground">Ready to attend</p>
              </CardContent>
            </Card>
          </motion.div>
        </div>

        {/* Main Content */}
        <Tabs defaultValue="all" className="space-y-4">
          <TabsList>
            <TabsTrigger value="all">All Events</TabsTrigger>
            <TabsTrigger value="enrolled">My Enrollments</TabsTrigger>
          </TabsList>

          <TabsContent value="all" className="space-y-4">
            <EventFilters onFilterChange={setFilters} />

            {isLoading ? (
              <div className="flex h-64 items-center justify-center">
                <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
              </div>
            ) : events.length === 0 ? (
              <Card>
                <CardContent className="flex h-64 items-center justify-center">
                  <div className="text-center">
                    <Calendar className="mx-auto mb-4 h-12 w-12 text-muted-foreground" />
                    <p className="text-lg font-medium">No events found</p>
                    <p className="text-sm text-muted-foreground">Try adjusting your filters</p>
                  </div>
                </CardContent>
              </Card>
            ) : (
              <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                {events.map((event) => (
                  <EventCard
                    key={event.id}
                    event={event}
                    onViewDetails={setSelectedEvent}
                    onEnroll={handleEnroll}
                    showEnroll
                  />
                ))}
              </div>
            )}
          </TabsContent>

          <TabsContent value="enrolled" className="space-y-4">
            {myEnrollments.length === 0 ? (
              <Card>
                <CardContent className="flex h-64 items-center justify-center">
                  <div className="text-center">
                    <Calendar className="mx-auto mb-4 h-12 w-12 text-muted-foreground" />
                    <p className="text-lg font-medium">No enrollments yet</p>
                    <p className="text-sm text-muted-foreground">Start exploring events to enroll</p>
                  </div>
                </CardContent>
              </Card>
            ) : (
              <div className="space-y-4">
                {myEnrollments.map((enrollment) => (
                  <Card key={enrollment.id}>
                    <CardContent className="flex items-center justify-between p-6">
                      <div className="flex-1">
                        <h3 className="font-semibold">{enrollment.event?.title}</h3>
                        <p className="text-sm text-muted-foreground">
                          {enrollment.event?.venue}
                        </p>
                      </div>
                      <Badge
                        variant={
                          enrollment.status === 'approved'
                            ? 'default'
                            : enrollment.status === 'pending'
                            ? 'secondary'
                            : 'destructive'
                        }
                      >
                        {enrollment.status}
                      </Badge>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </TabsContent>
        </Tabs>
      </div>

      {/* Event Details Modal */}
      <EventDetailsModal
        event={selectedEvent}
        open={!!selectedEvent}
        onClose={() => setSelectedEvent(null)}
        onEnroll={handleEnroll}
        showEnroll
      />

      {/* AI Chatbot */}
      <ChatBot />
    </DashboardLayout>
  );
};

export default StudentDashboard;
