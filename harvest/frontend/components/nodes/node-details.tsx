"use client";

import type { NodeResponse } from "@/lib/api-client";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { ArrowLeft } from "lucide-react";

interface NodeDetailsProps {
  node: NodeResponse;
  onBack: () => void;
}

export function NodeDetails({ node, onBack }: NodeDetailsProps) {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="icon" onClick={onBack}>
          <ArrowLeft className="h-5 w-5" />
        </Button>
        <div>
          <h2 className="text-2xl font-bold">{node.name}</h2>
          <Badge variant={node.status === "online" ? "default" : "secondary"}>
            {node.status}
          </Badge>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Hardware</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-muted-foreground">CPU Cores</span>
              <span>{node.cpu_cores}</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">RAM</span>
              <span>{node.ram_gb} GB</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">GPU</span>
              <span>{node.gpu_model || "None"}</span>
            </div>
            {node.gpu_vram_gb && (
              <>
                <Separator />
                <div className="flex justify-between">
                  <span className="text-muted-foreground">GPU VRAM</span>
                  <span>{node.gpu_vram_gb} GB</span>
                </div>
              </>
            )}
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">Disk</span>
              <span>{node.disk_gb} GB</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">Bandwidth</span>
              <span>{node.bandwidth_mbps} Mbps</span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Performance</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Uptime</span>
              <span>{Math.floor(node.uptime_seconds / 3600)} hours</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">Total Earned</span>
              <span>{node.total_earned.toFixed(4)} SOL</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">Hourly Rate</span>
              <span>{node.hourly_rate.toFixed(4)} SOL/hr</span>
            </div>
            <Separator />
            <div className="flex justify-between">
              <span className="text-muted-foreground">Registered</span>
              <span>{new Date(node.created_at).toLocaleDateString()}</span>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
