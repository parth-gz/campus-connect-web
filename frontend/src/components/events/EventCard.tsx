import { format } from 'date-fns';
import { Event } from '@/types';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardFooter } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Calendar, MapPin, Users, DollarSign } from 'lucide-react';
import { motion } from 'framer-motion';

interface EventCardProps {
  event: Event;
  onViewDetails: (event: Event) => void;
  onEnroll?: (event: Event) => void;
  showEnroll?: boolean;
}

export const EventCard: React.FC<EventCardProps> = ({
  event,
  onViewDetails,
  onEnroll,
  showEnroll = false,
}) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'published':
        return 'bg-success text-success-foreground';
      case 'draft':
        return 'bg-warning text-warning-foreground';
      case 'cancelled':
        return 'bg-destructive text-destructive-foreground';
      default:
        return 'bg-secondary text-secondary-foreground';
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      <Card className="group overflow-hidden transition-all hover:shadow-lg">
        {/* Image */}
        <div className="relative h-48 w-full overflow-hidden bg-muted">
          {event.image_url ? (
            <img
              src={event.image_url}
              alt={event.title}
              className="h-full w-full object-cover transition-transform group-hover:scale-105"
            />
          ) : (
            <div className="flex h-full w-full items-center justify-center gradient-primary">
              <Calendar className="h-16 w-16 text-white opacity-50" />
            </div>
          )}
          <Badge className={`absolute right-2 top-2 ${getStatusColor(event.status)}`}>
            {event.status}
          </Badge>
        </div>

        <CardContent className="p-4">
          <h3 className="mb-2 text-lg font-semibold line-clamp-1">{event.title}</h3>
          <p className="mb-4 text-sm text-muted-foreground line-clamp-2">
            {event.description || 'No description available'}
          </p>

          <div className="space-y-2">
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <Calendar className="h-4 w-4" />
              <span>{format(new Date(event.start_datetime), 'PPp')}</span>
            </div>

            {event.venue && (
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <MapPin className="h-4 w-4" />
                <span>{event.venue}</span>
              </div>
            )}

            <div className="flex items-center justify-between">
              {event.capacity && (
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <Users className="h-4 w-4" />
                  <span>Cap: {event.capacity}</span>
                </div>
              )}

              <div className="flex items-center gap-1 text-sm font-medium">
                <DollarSign className="h-4 w-4 text-success" />
                <span>{event.price > 0 ? `$${event.price}` : 'Free'}</span>
              </div>
            </div>
          </div>
        </CardContent>

        <CardFooter className="flex gap-2 p-4 pt-0">
          <Button
            variant="outline"
            className="flex-1"
            onClick={() => onViewDetails(event)}
          >
            View Details
          </Button>
          {showEnroll && onEnroll && event.status === 'published' && (
            <Button
              className="flex-1 gradient-primary"
              onClick={() => onEnroll(event)}
            >
              Enroll Now
            </Button>
          )}
        </CardFooter>
      </Card>
    </motion.div>
  );
};
