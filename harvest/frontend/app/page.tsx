import Link from "next/link";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";
import { Footer } from "@/components/layout/footer";
import { Sun, Cpu, Box, FlaskConical, Layers, ArrowRight } from "lucide-react";

const features = [
  {
    title: "AI Inference",
    description: "Run large language models and ML inference jobs on distributed GPUs.",
    icon: Cpu,
  },
  {
    title: "3D Rendering",
    description: "Offload Blender, Unreal, and other rendering workloads to powerful nodes.",
    icon: Box,
  },
  {
    title: "Batch Processing",
    description: "Process large datasets with parallel computing across multiple nodes.",
    icon: Layers,
  },
  {
    title: "Scientific Computing",
    description: "Run simulations, molecular dynamics, and research compute tasks.",
    icon: FlaskConical,
  },
];

const steps = [
  {
    step: "1",
    title: "Install Agent",
    description: "Download and run the SOL Harvest agent on your machine with one command.",
  },
  {
    step: "2",
    title: "Connect Node",
    description: "Your node automatically registers and starts receiving compute tasks.",
  },
  {
    step: "3",
    title: "Earn SOL",
    description: "Get paid in SOL for every compute cycle your node contributes.",
  },
];

export default function LandingPage() {
  return (
    <div className="flex flex-col min-h-screen">
      <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur">
        <div className="container flex h-14 items-center">
          <Link href="/" className="mr-6 flex items-center space-x-2">
            <Sun className="h-6 w-6 text-primary" />
            <span className="font-bold">SOL Harvest</span>
          </Link>
          <div className="ml-auto flex items-center space-x-4">
            <Link href="/login">
              <Button variant="ghost" size="sm">
                Sign in
              </Button>
            </Link>
            <Link href="/register">
              <Button size="sm">Get Started</Button>
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1">
        {/* Hero Section */}
        <section className="container flex flex-col items-center justify-center gap-4 py-24 md:py-32 text-center">
          <h1 className="text-4xl font-bold tracking-tight sm:text-5xl md:text-6xl lg:text-7xl">
            Monetize Your{" "}
            <span className="text-primary">Idle Compute</span>
          </h1>
          <p className="max-w-[700px] text-lg text-muted-foreground md:text-xl">
            Rent GPU/CPU power for AI, rendering, and batch jobs. Or share your
            idle resources and earn SOL tokens.
          </p>
          <div className="flex flex-col gap-4 sm:flex-row">
            <Link href="/register">
              <Button size="lg">
                Start Earning
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
            <Link href="/register">
              <Button variant="outline" size="lg">
                Rent Compute
              </Button>
            </Link>
          </div>
        </section>

        {/* Features Grid */}
        <section className="container py-16">
          <h2 className="text-3xl font-bold text-center mb-12">
            What You Can Run
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature) => (
              <Card key={feature.title} className="text-center">
                <CardHeader>
                  <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-primary/10">
                    <feature.icon className="h-6 w-6 text-primary" />
                  </div>
                  <CardTitle className="text-lg">{feature.title}</CardTitle>
                  <CardDescription>{feature.description}</CardDescription>
                </CardHeader>
              </Card>
            ))}
          </div>
        </section>

        {/* How It Works */}
        <section className="container py-16 border-t">
          <h2 className="text-3xl font-bold text-center mb-12">
            How It Works
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {steps.map((item) => (
              <div key={item.step} className="text-center">
                <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-primary text-primary-foreground font-bold text-lg">
                  {item.step}
                </div>
                <h3 className="text-xl font-semibold mb-2">{item.title}</h3>
                <p className="text-muted-foreground">{item.description}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Stats Section */}
        <section className="container py-16 border-t">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 text-center">
            <div>
              <div className="text-4xl font-bold text-primary">1,200+</div>
              <p className="text-muted-foreground mt-1">Total Nodes</p>
            </div>
            <div>
              <div className="text-4xl font-bold text-primary">50,000+</div>
              <p className="text-muted-foreground mt-1">Tasks Completed</p>
            </div>
            <div>
              <div className="text-4xl font-bold text-primary">25,000+</div>
              <p className="text-muted-foreground mt-1">SOL Distributed</p>
            </div>
          </div>
        </section>

        {/* Pricing Section */}
        <section className="container py-16 border-t">
          <h2 className="text-3xl font-bold text-center mb-12">
            Simple Pricing
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-4xl mx-auto">
            <Card>
              <CardHeader className="text-center">
                <CardTitle>CPU Only</CardTitle>
                <CardDescription>Basic compute tasks</CardDescription>
                <div className="text-3xl font-bold mt-4">
                  0.01 <span className="text-sm text-muted-foreground">SOL/hr</span>
                </div>
              </CardHeader>
            </Card>
            <Card className="border-primary">
              <CardHeader className="text-center">
                <CardTitle>GPU Standard</CardTitle>
                <CardDescription>AI inference and rendering</CardDescription>
                <div className="text-3xl font-bold mt-4">
                  0.05 <span className="text-sm text-muted-foreground">SOL/hr</span>
                </div>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="text-center">
                <CardTitle>GPU Premium</CardTitle>
                <CardDescription>High-end GPU workloads</CardDescription>
                <div className="text-3xl font-bold mt-4">
                  0.15 <span className="text-sm text-muted-foreground">SOL/hr</span>
                </div>
              </CardHeader>
            </Card>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
