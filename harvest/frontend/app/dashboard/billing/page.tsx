"use client";

import { useState, useEffect } from "react";
import { apiClient, type TransactionResponse } from "@/lib/api-client";
import { WalletCard } from "@/components/payments/wallet-card";
import { DepositDialog } from "@/components/payments/deposit-dialog";
import { WithdrawForm } from "@/components/payments/withdraw-form";
import { TransactionTable } from "@/components/payments/transaction-table";
import { Button } from "@/components/ui/button";

export default function BillingPage() {
  const [balance, setBalance] = useState(0);
  const [transactions, setTransactions] = useState<TransactionResponse[]>([]);
  const [showDeposit, setShowDeposit] = useState(false);
  const [showWithdraw, setShowWithdraw] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  async function loadData() {
    try {
      const [balanceRes, txRes] = await Promise.all([
        apiClient.wallet.getBalance(),
        apiClient.wallet.getTransactions(),
      ]);
      setBalance(balanceRes.data.balance);
      setTransactions(txRes.data.items);
    } catch {
      // handle error silently
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Billing</h2>
        <p className="text-muted-foreground">
          Manage your wallet and transactions.
        </p>
      </div>

      <WalletCard balance={balance} loading={loading} />

      <div className="flex gap-4">
        <Button onClick={() => setShowDeposit(true)}>Deposit</Button>
        <Button variant="outline" onClick={() => setShowWithdraw(true)}>
          Withdraw
        </Button>
      </div>

      <TransactionTable transactions={transactions} loading={loading} />

      <DepositDialog
        open={showDeposit}
        onOpenChange={setShowDeposit}
        onSuccess={loadData}
      />
      <WithdrawForm
        open={showWithdraw}
        onOpenChange={setShowWithdraw}
        onSuccess={loadData}
      />
    </div>
  );
}
