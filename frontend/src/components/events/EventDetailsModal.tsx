import { format } from 'date-fns';
import { Event } from '@/types';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Calendar, MapPin, Users, DollarSign, User } from 'lucide-react';
import { Separator } from '@/components/ui/separator';

interface EventDetailsModalProps {
  event: Event | null;
  open: boolean;
  onClose: () => void;
  onEnroll?: (event: Event) => void;
  showEnroll?: boolean;
}

export const EventDetailsModal: React.FC<EventDetailsModalProps> = ({
  event,
  open,
  onClose,
  onEnroll,
  showEnroll = false,
}) => {
  if (!event) return null;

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
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <div className="flex items-start justify-between">
            <DialogTitle className="text-2xl">{event.title}</DialogTitle>
            <Badge className={getStatusColor(event.status)}>
              {event.status}
            </Badge>
          </div>
        </DialogHeader>

        {event.image_url && (
          <div className="relative h-64 w-full overflow-hidden rounded-lg">
            <img
              src={event.image_url}
              alt={event.title}
              className="h-full w-full object-cover"
            />
          </div>
        )}

        <div className="space-y-4">
          <div>
            <h3 className="mb-2 font-semibold">Description</h3>
            <p className="text-muted-foreground">
              {event.description || 'No description available'}
            </p>
          </div>

          <Separator />

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="flex items-start gap-3">
              <Calendar className="mt-0.5 h-5 w-5 text-primary" />
              <div>
                <p className="text-sm font-medium">Start Time</p>
                <p className="text-sm text-muted-foreground">
                  {format(new Date(event.start_datetime), 'PPp')}
                </p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <Calendar className="mt-0.5 h-5 w-5 text-primary" />
              <div>
                <p className="text-sm font-medium">End Time</p>
                <p className="text-sm text-muted-foreground">
                  {format(new Date(event.end_datetime), 'PPp')}
                </p>
              </div>
            </div>

            {event.venue && (
              <div className="flex items-start gap-3">
                <MapPin className="mt-0.5 h-5 w-5 text-primary" />
                <div>
                  <p className="text-sm font-medium">Venue</p>
                  <p className="text-sm text-muted-foreground">{event.venue}</p>
                </div>
              </div>
            )}

            {event.capacity && (
              <div className="flex items-start gap-3">
                <Users className="mt-0.5 h-5 w-5 text-primary" />
                <div>
                  <p className="text-sm font-medium">Capacity</p>
                  <p className="text-sm text-muted-foreground">{event.capacity} attendees</p>
                </div>
              </div>
            )}

            <div className="flex items-start gap-3">
              <DollarSign className="mt-0.5 h-5 w-5 text-success" />
              <div>
                <p className="text-sm font-medium">Registration Fee</p>
                <p className="text-sm font-semibold text-success">
                  {event.price > 0 ? `$${event.price}` : 'Free'}
                </p>
              </div>
            </div>

            {event.creator && (
              <div className="flex items-start gap-3">
                <User className="mt-0.5 h-5 w-5 text-primary" />
                <div>
                  <p className="text-sm font-medium">Organized By</p>
                  <p className="text-sm text-muted-foreground">{event.creator.name}</p>
                </div>
              </div>
            )}
          </div>

          {showEnroll && onEnroll && event.status === 'published' && (
            <>
              <Separator />
              <Button
                className="w-full gradient-primary"
                size="lg"
                onClick={() => onEnroll(event)}
              >
                Enroll in This Event
              </Button>
            </>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
};
