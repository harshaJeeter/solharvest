"use client";

import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Copy } from "lucide-react";

interface RegisterNodeDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

const installCommand = `curl -sSL https://solharvest.io/install.sh | bash`;

export function RegisterNodeDialog({
  open,
  onOpenChange,
}: RegisterNodeDialogProps) {
  function copyCommand() {
    navigator.clipboard.writeText(installCommand);
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Register a New Node</DialogTitle>
          <DialogDescription>
            Install the SOL Harvest agent on your machine to start earning.
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-4">
          <div>
            <p className="text-sm font-medium mb-2">
              Run this command on your machine:
            </p>
            <div className="flex items-center gap-2">
              <code className="flex-1 p-3 bg-muted rounded-md text-sm font-mono overflow-x-auto">
                {installCommand}
              </code>
              <Button variant="outline" size="icon" onClick={copyCommand}>
                <Copy className="h-4 w-4" />
              </Button>
            </div>
          </div>
          <div className="space-y-2 text-sm text-muted-foreground">
            <p>The agent will:</p>
            <ul className="list-disc pl-5 space-y-1">
              <li>Detect your hardware (CPU, RAM, GPU)</li>
              <li>Register with the SOL Harvest network</li>
              <li>Start accepting compute tasks</li>
              <li>Report earnings to your dashboard</li>
            </ul>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
