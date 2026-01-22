import { useState } from 'react';
import { ChevronDown, ChevronRight, CheckCircle2, Circle, Clock, XCircle, GitBranch } from 'lucide-react';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { cn } from '../lib/utils';
import type { Subtask, SubtaskStatus } from '../../shared/types';

interface SubtaskListProps {
  subtasks: Subtask[];
  className?: string;
}

const StatusIcon: Record<SubtaskStatus, typeof Circle> = {
  pending: Clock,
  in_progress: Circle,
  completed: CheckCircle2,
  failed: XCircle
};

const StatusColor: Record<SubtaskStatus, string> = {
  pending: 'text-muted-foreground',
  in_progress: 'text-blue-500 animate-pulse',
  completed: 'text-green-500',
  failed: 'text-red-500'
};

const StatusLabel: Record<SubtaskStatus, string> = {
  pending: 'Pending',
  in_progress: 'In Progress',
  completed: 'Completed',
  failed: 'Failed'
};

export function SubtaskList({ subtasks, className }: SubtaskListProps) {
  const [isExpanded, setIsExpanded] = useState(true);

  if (!subtasks || subtasks.length === 0) {
    return null;
  }

  // Calculate progress
  const completedCount = subtasks.filter(st => st.status === 'completed').length;
  const failedCount = subtasks.filter(st => st.status === 'failed').length;
  const inProgressCount = subtasks.filter(st => st.status === 'in_progress').length;
  const totalCount = subtasks.length;
  const progressPercent = totalCount > 0 ? (completedCount / totalCount) * 100 : 0;

  // Find dependencies
  const findSubtaskDependencies = (subtaskId: string): string[] => {
    const subtask = subtasks.find(st => st.id === subtaskId);
    if (!subtask?.depends_on) return [];
    return subtask.depends_on
      .map(depId => subtasks.find(st => st.id === depId)?.title || `#${depId}`)
      .filter(Boolean);
  };

  return (
    <div className={cn('mt-3 border-t border-border pt-3', className)}>
      {/* Header with progress */}
      <div
        className="flex items-center justify-between cursor-pointer hover:bg-accent/50 rounded-md px-2 py-1 -mx-2"
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <div className="flex items-center gap-2 flex-1">
          {isExpanded ? (
            <ChevronDown className="h-4 w-4 text-muted-foreground" />
          ) : (
            <ChevronRight className="h-4 w-4 text-muted-foreground" />
          )}
          <span className="text-sm font-medium">
            Subtasks ({completedCount}/{totalCount})
          </span>
          {inProgressCount > 0 && (
            <Badge variant="secondary" className="text-xs">
              {inProgressCount} active
            </Badge>
          )}
          {failedCount > 0 && (
            <Badge variant="destructive" className="text-xs">
              {failedCount} failed
            </Badge>
          )}
        </div>
        <span className="text-xs text-muted-foreground">
          {Math.round(progressPercent)}%
        </span>
      </div>

      {/* Progress bar */}
      <Progress value={progressPercent} className="h-1.5 mt-2" />

      {/* Subtask list */}
      {isExpanded && (
        <div className="mt-3 space-y-2">
          {subtasks.map((subtask) => {
            const Icon = StatusIcon[subtask.status];
            const dependencies = findSubtaskDependencies(subtask.id);

            return (
              <div
                key={subtask.id}
                className="flex items-start gap-2 text-sm p-2 rounded-md hover:bg-accent/50 transition-colors"
              >
                <Icon className={cn('h-4 w-4 mt-0.5 flex-shrink-0', StatusColor[subtask.status])} />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className={cn(
                      'font-medium',
                      subtask.status === 'completed' && 'line-through text-muted-foreground',
                      subtask.status === 'failed' && 'text-red-500'
                    )}>
                      {subtask.title}
                    </span>
                    {dependencies.length > 0 && (
                      <div className="flex items-center gap-1 text-xs text-muted-foreground">
                        <GitBranch className="h-3 w-3" />
                        <span title={`Depends on: ${dependencies.join(', ')}`}>
                          {dependencies.length} dep{dependencies.length > 1 ? 's' : ''}
                        </span>
                      </div>
                    )}
                  </div>
                  {subtask.description && (
                    <p className="text-xs text-muted-foreground mt-1 line-clamp-2">
                      {subtask.description}
                    </p>
                  )}
                  {subtask.files && subtask.files.length > 0 && (
                    <div className="mt-1 flex flex-wrap gap-1">
                      {subtask.files.slice(0, 3).map((file, idx) => (
                        <Badge key={idx} variant="outline" className="text-xs font-mono">
                          {file.split('/').pop()}
                        </Badge>
                      ))}
                      {subtask.files.length > 3 && (
                        <Badge variant="outline" className="text-xs">
                          +{subtask.files.length - 3} more
                        </Badge>
                      )}
                    </div>
                  )}
                </div>
                <Badge
                  variant={subtask.status === 'completed' ? 'default' : 'secondary'}
                  className="text-xs flex-shrink-0"
                >
                  {StatusLabel[subtask.status]}
                </Badge>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
