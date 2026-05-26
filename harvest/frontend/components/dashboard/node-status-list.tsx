"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { apiClient, type NodeResponse } from "@/lib/api-client";
import { Server } from "lucide-react";

export function NodeStatusList() {
  const [nodes, setNodes] = useState<NodeResponse[]>([]);

  useEffect(() => {
    async function load() {
      try {
        const response = await apiClient.nodes.list();
        setNodes(response.data.slice(0, 5));
      } catch {
        // handle error silently
      }
    }
    load();
  }, []);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Server className="h-5 w-5" />
          Node Status
        </CardTitle>
      </CardHeader>
      <CardContent>
        {nodes.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            No nodes registered yet.
          </p>
        ) : (
          <div className="space-y-3">
            {nodes.map((node) => (
              <div
                key={node.id}
                className="flex items-center justify-between border-b pb-3 last:border-0 last:pb-0"
              >
                <div>
                  <p className="text-sm font-medium">{node.name}</p>
                  <p className="text-xs text-muted-foreground">
                    {node.cpu_cores} CPU, {node.ram_gb} GB RAM
                  </p>
                </div>
                <Badge
                  variant={
                    node.status === "online" ? "default" : "secondary"
                  }
                >
                  {node.status}
                </Badge>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
