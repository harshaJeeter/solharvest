"use client";

import type { NodeResponse } from "@/lib/api-client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Cpu, HardDrive, MonitorSpeaker } from "lucide-react";

interface NodeCardProps {
  node: NodeResponse;
  onClick?: () => void;
}

export function NodeCard({ node, onClick }: NodeCardProps) {
  return (
    <Card className="cursor-pointer hover:border-primary/50 transition-colors" onClick={onClick}>
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <CardTitle className="text-base">{node.name}</CardTitle>
        <Badge variant={node.status === "online" ? "default" : "secondary"}>
          {node.status}
        </Badge>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-3 gap-2 text-sm text-muted-foreground">
          <div className="flex items-center gap-1">
            <Cpu className="h-3 w-3" />
            {node.cpu_cores} cores
          </div>
          <div className="flex items-center gap-1">
            <HardDrive className="h-3 w-3" />
            {node.ram_gb} GB
          </div>
          <div className="flex items-center gap-1">
            <MonitorSpeaker className="h-3 w-3" />
            {node.gpu_model || "No GPU"}
          </div>
        </div>
        <p className="text-sm mt-2">
          Earned: {node.total_earned.toFixed(4)} SOL
        </p>
      </CardContent>
    </Card>
  );
}
