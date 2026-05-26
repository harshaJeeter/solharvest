"use client";

import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Activity } from "lucide-react";

const activities = [
  { id: 1, message: "Node worker-01 came online", time: "2 minutes ago" },
  { id: 2, message: "Task ml-inference completed", time: "15 minutes ago" },
  { id: 3, message: "Received 0.05 SOL payment", time: "1 hour ago" },
  { id: 4, message: "Node gpu-render-02 started task", time: "2 hours ago" },
  { id: 5, message: "New task submitted: batch-process", time: "3 hours ago" },
];

export function ActivityFeed() {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Activity className="h-5 w-5" />
          Recent Activity
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {activities.map((item) => (
            <div
              key={item.id}
              className="flex items-start justify-between border-b pb-3 last:border-0 last:pb-0"
            >
              <p className="text-sm">{item.message}</p>
              <span className="text-xs text-muted-foreground whitespace-nowrap ml-4">
                {item.time}
              </span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
