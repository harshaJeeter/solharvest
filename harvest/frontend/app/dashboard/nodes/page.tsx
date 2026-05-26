"use client";

import { useState, useEffect } from "react";
import { apiClient, type NodeResponse } from "@/lib/api-client";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { RegisterNodeDialog } from "@/components/nodes/register-node-dialog";
import { NodeDetails } from "@/components/nodes/node-details";
import { Plus } from "lucide-react";

export default function NodesPage() {
  const [nodes, setNodes] = useState<NodeResponse[]>([]);
  const [selectedNode, setSelectedNode] = useState<NodeResponse | null>(null);
  const [showRegister, setShowRegister] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadNodes();
  }, []);

  async function loadNodes() {
    try {
      const response = await apiClient.nodes.list();
      setNodes(response.data);
    } catch {
      // handle error silently
    } finally {
      setLoading(false);
    }
  }

  function getStatusColor(status: string) {
    switch (status) {
      case "online":
        return "default";
      case "offline":
        return "secondary";
      case "busy":
        return "outline";
      default:
        return "secondary";
    }
  }

  if (selectedNode) {
    return (
      <NodeDetails
        node={selectedNode}
        onBack={() => setSelectedNode(null)}
      />
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">Nodes</h2>
          <p className="text-muted-foreground">
            Manage your compute nodes.
          </p>
        </div>
        <Button onClick={() => setShowRegister(true)}>
          <Plus className="mr-2 h-4 w-4" />
          Register New Node
        </Button>
      </div>

      {loading ? (
        <div className="text-center py-12 text-muted-foreground">
          Loading nodes...
        </div>
      ) : nodes.length === 0 ? (
        <div className="text-center py-12">
          <p className="text-muted-foreground mb-4">
            No nodes registered yet.
          </p>
          <Button onClick={() => setShowRegister(true)}>
            Register Your First Node
          </Button>
        </div>
      ) : (
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Name</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>CPU</TableHead>
              <TableHead>RAM</TableHead>
              <TableHead>GPU</TableHead>
              <TableHead>Uptime</TableHead>
              <TableHead>Earnings</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {nodes.map((node) => (
              <TableRow
                key={node.id}
                className="cursor-pointer"
                onClick={() => setSelectedNode(node)}
              >
                <TableCell className="font-medium">{node.name}</TableCell>
                <TableCell>
                  <Badge variant={getStatusColor(node.status)}>
                    {node.status}
                  </Badge>
                </TableCell>
                <TableCell>{node.cpu_cores} cores</TableCell>
                <TableCell>{node.ram_gb} GB</TableCell>
                <TableCell>{node.gpu_model || "None"}</TableCell>
                <TableCell>
                  {Math.floor(node.uptime_seconds / 3600)}h
                </TableCell>
                <TableCell>{node.total_earned.toFixed(4)} SOL</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}

      <RegisterNodeDialog
        open={showRegister}
        onOpenChange={setShowRegister}
      />
    </div>
  );
}
