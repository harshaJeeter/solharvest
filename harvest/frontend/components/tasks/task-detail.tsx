"use client";

import type { TaskResponse } from "@/lib/api-client";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { TaskStatusBadge } from "./task-status-badge";
import { Separator } from "@/components/ui/separator";
import { ArrowLeft } from "lucide-react";

interface TaskDetailProps {
  task: TaskResponse;
  onBack: () => void;
  onCancel: () => void;
}

export function TaskDetail({ task, onBack, onCancel }: TaskDetailProps) {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="icon" onClick={onBack}>
          <ArrowLeft className="h-5 w-5" />
        </Button>
        <div>
          <h2 className="text-2xl font-bold">{task.title}</h2>
          <TaskStatusBadge status={task.status} />
        </div>
        {task.status === "pending" && (
          <Button
            variant="destructive"
            size="sm"
            className="ml-auto"
            onClick={onCancel}
          >
            Cancel Task
          </Button>
        )}
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Configuration</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Type</span>
              <span>{task.type}</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">Docker Image</span>
              <span className="font-mono text-xs">{task.docker_image}</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">Command</span>
              <span className="font-mono text-xs max-w-[200px] truncate">
                {task.command}
              </span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">CPU Required</span>
              <span>{task.cpu_required} cores</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">RAM Required</span>
              <span>{task.ram_required} GB</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">GPU Required</span>
              <span>{task.gpu_required ? "Yes" : "No"}</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">Timeout</span>
              <span>{task.timeout_seconds}s</span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Execution</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Cost</span>
              <span>{task.cost.toFixed(4)} SOL</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">Created</span>
              <span>{new Date(task.created_at).toLocaleString()}</span>
            </div>
            {task.started_at && (
              <>
                <Separator />
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Started</span>
                  <span>{new Date(task.started_at).toLocaleString()}</span>
                </div>
              </>
            )}
            {task.completed_at && (
              <>
                <Separator />
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Completed</span>
                  <span>{new Date(task.completed_at).toLocaleString()}</span>
                </div>
              </>
            )}
          </CardContent>
        </Card>
      </div>

      {task.output && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Output</CardTitle>
          </CardHeader>
          <CardContent>
            <pre className="p-4 bg-muted rounded-md text-sm font-mono overflow-x-auto whitespace-pre-wrap">
              {task.output}
            </pre>
          </CardContent>
        </Card>
      )}

      {task.error && (
        <Card className="border-destructive">
          <CardHeader>
            <CardTitle className="text-base text-destructive">Error</CardTitle>
          </CardHeader>
          <CardContent>
            <pre className="p-4 bg-destructive/10 rounded-md text-sm font-mono overflow-x-auto whitespace-pre-wrap">
              {task.error}
            </pre>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
