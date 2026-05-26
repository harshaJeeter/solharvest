"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { apiClient } from "@/lib/api-client";
import { Server, ListTodo, Coins, Wallet } from "lucide-react";

export function StatsCards() {
  const [stats, setStats] = useState({
    activeNodes: 0,
    runningTasks: 0,
    totalEarned: 0,
    balance: 0,
  });

  useEffect(() => {
    async function load() {
      try {
        const [nodesRes, balanceRes] = await Promise.all([
          apiClient.nodes.list(),
          apiClient.wallet.getBalance(),
        ]);
        setStats({
          activeNodes: nodesRes.data.filter((n) => n.status === "online").length,
          runningTasks: 0,
          totalEarned: nodesRes.data.reduce((sum, n) => sum + n.total_earned, 0),
          balance: balanceRes.data.balance,
        });
      } catch {
        // handle error silently
      }
    }
    load();
  }, []);

  const cards = [
    {
      title: "Active Nodes",
      value: stats.activeNodes.toString(),
      icon: Server,
    },
    {
      title: "Running Tasks",
      value: stats.runningTasks.toString(),
      icon: ListTodo,
    },
    {
      title: "Total Earned",
      value: `${stats.totalEarned.toFixed(4)} SOL`,
      icon: Coins,
    },
    {
      title: "Wallet Balance",
      value: `${stats.balance.toFixed(4)} SOL`,
      icon: Wallet,
    },
  ];

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      {cards.map((card) => (
        <Card key={card.title}>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">{card.title}</CardTitle>
            <card.icon className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{card.value}</div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
