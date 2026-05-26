"use client";

import { useEffect, useState } from "react";
import { apiClient, type StatsResponse } from "@/lib/api-client";

const fallbackStats = {
  total_nodes: 1200,
  completed_tasks: 50000,
  total_sol_distributed: 25000,
};

export function LiveStats() {
  const [stats, setStats] = useState<StatsResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiClient.stats
      .get()
      .then((res) => {
        setStats(res.data);
      })
      .catch(() => {
        // Fall back to static numbers on error
        setStats(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const totalNodes = stats?.total_nodes ?? fallbackStats.total_nodes;
  const completedTasks = stats?.completed_tasks ?? fallbackStats.completed_tasks;
  const solDistributed =
    stats?.total_sol_distributed ?? fallbackStats.total_sol_distributed;

  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 text-center">
        {[1, 2, 3].map((i) => (
          <div key={i}>
            <div className="h-10 w-24 mx-auto rounded bg-muted animate-pulse" />
            <div className="h-4 w-32 mx-auto mt-2 rounded bg-muted animate-pulse" />
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-8 text-center">
      <div>
        <div className="text-4xl font-bold text-primary">
          {totalNodes.toLocaleString()}+
        </div>
        <p className="text-muted-foreground mt-1">Total Nodes</p>
      </div>
      <div>
        <div className="text-4xl font-bold text-primary">
          {completedTasks.toLocaleString()}+
        </div>
        <p className="text-muted-foreground mt-1">Tasks Completed</p>
      </div>
      <div>
        <div className="text-4xl font-bold text-primary">
          {solDistributed.toLocaleString()}+
        </div>
        <p className="text-muted-foreground mt-1">SOL Distributed</p>
      </div>
    </div>
  );
}
