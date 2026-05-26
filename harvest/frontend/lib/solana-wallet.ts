"use client";

import {
  Connection,
  PublicKey,
  Transaction,
  SystemProgram,
  LAMPORTS_PER_SOL,
} from "@solana/web3.js";

interface PhantomProvider {
  isPhantom?: boolean;
  connect: () => Promise<{ publicKey: PublicKey }>;
  disconnect: () => Promise<void>;
  signTransaction: (transaction: Transaction) => Promise<Transaction>;
  publicKey: PublicKey | null;
}

declare global {
  interface Window {
    solana?: PhantomProvider;
    solflare?: PhantomProvider;
  }
}

const RPC_URL =
  process.env.NEXT_PUBLIC_SOLANA_RPC_URL ||
  "https://api.devnet.solana.com";

function getProvider(): PhantomProvider | null {
  if (typeof window === "undefined") return null;
  if (window.solana?.isPhantom) return window.solana;
  if (window.solflare) return window.solflare;
  return null;
}

export async function connectWallet(): Promise<string | null> {
  const provider = getProvider();
  if (!provider) {
    throw new Error(
      "No Solana wallet found. Please install Phantom or Solflare."
    );
  }
  const response = await provider.connect();
  return response.publicKey.toString();
}

export async function getBalance(address: string): Promise<number> {
  const connection = new Connection(RPC_URL);
  const publicKey = new PublicKey(address);
  const balance = await connection.getBalance(publicKey);
  return balance / LAMPORTS_PER_SOL;
}

export async function sendTransaction(
  to: string,
  amount: number
): Promise<string> {
  const provider = getProvider();
  if (!provider || !provider.publicKey) {
    throw new Error("Wallet not connected");
  }

  const connection = new Connection(RPC_URL);
  const toPublicKey = new PublicKey(to);

  const transaction = new Transaction().add(
    SystemProgram.transfer({
      fromPubkey: provider.publicKey,
      toPubkey: toPublicKey,
      lamports: Math.round(amount * LAMPORTS_PER_SOL),
    })
  );

  const { blockhash } = await connection.getLatestBlockhash();
  transaction.recentBlockhash = blockhash;
  transaction.feePayer = provider.publicKey;

  const signed = await provider.signTransaction(transaction);
  const signature = await connection.sendRawTransaction(signed.serialize());
  await connection.confirmTransaction(signature);

  return signature;
}

export async function disconnectWallet(): Promise<void> {
  const provider = getProvider();
  if (provider) {
    await provider.disconnect();
  }
}
