"use client";

import { useState } from "react";
import { apiClient } from "@/lib/api-client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

interface CreateTaskFormProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onCreated: () => void;
}

export function CreateTaskForm({
  open,
  onOpenChange,
  onCreated,
}: CreateTaskFormProps) {
  const [title, setTitle] = useState("");
  const [type, setType] = useState("inference");
  const [dockerImage, setDockerImage] = useState("");
  const [command, setCommand] = useState("");
  const [cpuRequired, setCpuRequired] = useState("2");
  const [ramRequired, setRamRequired] = useState("4");
  const [gpuRequired, setGpuRequired] = useState(false);
  const [timeout, setTimeout] = useState("3600");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await apiClient.tasks.create({
        title,
        type,
        docker_image: dockerImage,
        command,
        cpu_required: parseInt(cpuRequired),
        ram_required: parseInt(ramRequired),
        gpu_required: gpuRequired,
        timeout_seconds: parseInt(timeout),
      });
      onCreated();
      resetForm();
    } catch {
      setError("Failed to create task");
    } finally {
      setLoading(false);
    }
  }

  function resetForm() {
    setTitle("");
    setType("inference");
    setDockerImage("");
    setCommand("");
    setCpuRequired("2");
    setRamRequired("4");
    setGpuRequired(false);
    setTimeout("3600");
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <DialogTitle>Create Task</DialogTitle>
          <DialogDescription>
            Submit a new compute task to the network.
          </DialogDescription>
        </DialogHeader>
        <form onSubmit={handleSubmit} className="space-y-4">
          {error && (
            <div className="p-3 text-sm text-destructive bg-destructive/10 rounded-md">
              {error}
            </div>
          )}
          <div className="space-y-2">
            <Label htmlFor="title">Title</Label>
            <Input
              id="title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="type">Type</Label>
            <select
              id="type"
              value={type}
              onChange={(e) => setType(e.target.value)}
              className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
            >
              <option value="inference">AI Inference</option>
              <option value="rendering">3D Rendering</option>
              <option value="batch">Batch Processing</option>
              <option value="scientific">Scientific Computing</option>
            </select>
          </div>
          <div className="space-y-2">
            <Label htmlFor="docker_image">Docker Image</Label>
            <Input
              id="docker_image"
              value={dockerImage}
              onChange={(e) => setDockerImage(e.target.value)}
              placeholder="e.g., pytorch/pytorch:latest"
              required
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="command">Command</Label>
            <textarea
              id="command"
              value={command}
              onChange={(e) => setCommand(e.target.value)}
              placeholder="python train.py --epochs 10"
              className="flex min-h-[80px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
              required
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="cpu">CPU Cores</Label>
              <Input
                id="cpu"
                type="number"
                value={cpuRequired}
                onChange={(e) => setCpuRequired(e.target.value)}
                min="1"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="ram">RAM (GB)</Label>
              <Input
                id="ram"
                type="number"
                value={ramRequired}
                onChange={(e) => setRamRequired(e.target.value)}
                min="1"
              />
            </div>
          </div>
          <div className="flex items-center gap-2">
            <input
              id="gpu"
              type="checkbox"
              checked={gpuRequired}
              onChange={(e) => setGpuRequired(e.target.checked)}
              className="rounded"
            />
            <Label htmlFor="gpu">Requires GPU</Label>
          </div>
          <div className="space-y-2">
            <Label htmlFor="timeout">Timeout (seconds)</Label>
            <Input
              id="timeout"
              type="number"
              value={timeout}
              onChange={(e) => setTimeout(e.target.value)}
              min="60"
            />
          </div>
          <DialogFooter>
            <Button type="submit" disabled={loading}>
              {loading ? "Creating..." : "Create Task"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
