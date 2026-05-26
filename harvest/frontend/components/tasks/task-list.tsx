"use client";

import type { TaskResponse } from "@/lib/api-client";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { TaskStatusBadge } from "./task-status-badge";

interface TaskListProps {
  tasks: TaskResponse[];
  onSelect: (task: TaskResponse) => void;
}

export function TaskList({ tasks, onSelect }: TaskListProps) {
  if (tasks.length === 0) {
    return (
      <p className="text-center text-muted-foreground py-8">No tasks found.</p>
    );
  }

  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Title</TableHead>
          <TableHead>Type</TableHead>
          <TableHead>Status</TableHead>
          <TableHead>Cost</TableHead>
          <TableHead>Created</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {tasks.map((task) => (
          <TableRow
            key={task.id}
            className="cursor-pointer"
            onClick={() => onSelect(task)}
          >
            <TableCell className="font-medium">{task.title}</TableCell>
            <TableCell>{task.type}</TableCell>
            <TableCell>
              <TaskStatusBadge status={task.status} />
            </TableCell>
            <TableCell>{task.cost.toFixed(4)} SOL</TableCell>
            <TableCell>
              {new Date(task.created_at).toLocaleDateString()}
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
