import { useState } from 'react';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Search, SlidersHorizontal, X } from 'lucide-react';
import { EventFilters as Filters } from '@/types';

interface EventFiltersProps {
  onFilterChange: (filters: Filters) => void;
}

export const EventFilters: React.FC<EventFiltersProps> = ({ onFilterChange }) => {
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState<string>('all');
  const [showAdvanced, setShowAdvanced] = useState(false);

  const handleSearch = () => {
    const filters: Filters = {
      search: search || undefined,
      status: status !== 'all' ? (status as any) : undefined,
    };
    onFilterChange(filters);
  };

  const handleReset = () => {
    setSearch('');
    setStatus('all');
    onFilterChange({});
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-4 sm:flex-row">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search events..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            className="pl-9"
          />
        </div>

        <Select value={status} onValueChange={setStatus}>
          <SelectTrigger className="w-full sm:w-[180px]">
            <SelectValue placeholder="Status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Status</SelectItem>
            <SelectItem value="published">Published</SelectItem>
            <SelectItem value="draft">Draft</SelectItem>
            <SelectItem value="cancelled">Cancelled</SelectItem>
          </SelectContent>
        </Select>

        <div className="flex gap-2">
          <Button onClick={handleSearch} className="gradient-primary">
            <Search className="h-4 w-4 sm:mr-2" />
            <span className="hidden sm:inline">Search</span>
          </Button>
          <Button variant="outline" onClick={handleReset}>
            <X className="h-4 w-4 sm:mr-2" />
            <span className="hidden sm:inline">Reset</span>
          </Button>
        </div>
      </div>

      {showAdvanced && (
        <div className="grid gap-4 rounded-lg border bg-card p-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="space-y-2">
            <label className="text-sm font-medium">Min Price</label>
            <Input type="number" placeholder="0" min="0" />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Max Price</label>
            <Input type="number" placeholder="1000" min="0" />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Start Date</label>
            <Input type="date" />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">End Date</label>
            <Input type="date" />
          </div>
        </div>
      )}

      <Button
        variant="ghost"
        size="sm"
        onClick={() => setShowAdvanced(!showAdvanced)}
        className="text-muted-foreground"
      >
        <SlidersHorizontal className="mr-2 h-4 w-4" />
        {showAdvanced ? 'Hide' : 'Show'} Advanced Filters
      </Button>
    </div>
  );
};
