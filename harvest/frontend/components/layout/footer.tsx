import Link from "next/link";
import { Sun } from "lucide-react";

export function Footer() {
  return (
    <footer className="border-t">
      <div className="container flex flex-col items-center justify-between gap-4 py-10 md:h-24 md:flex-row md:py-0">
        <div className="flex flex-col items-center gap-4 px-8 md:flex-row md:gap-2 md:px-0">
          <Sun className="h-5 w-5 text-primary" />
          <p className="text-center text-sm leading-loose md:text-left">
            &copy; {new Date().getFullYear()} SOL Harvest. All rights reserved.
          </p>
        </div>
        <div className="flex items-center space-x-4 text-sm text-muted-foreground">
          <Link href="#" className="hover:text-foreground transition-colors" title="Coming soon">
            Docs
          </Link>
          <Link
            href="#"
            className="hover:text-foreground transition-colors"
            title="Coming soon"
          >
            Privacy
          </Link>
          <Link
            href="#"
            className="hover:text-foreground transition-colors"
            title="Coming soon"
          >
            Terms
          </Link>
        </div>
      </div>
    </footer>
  );
}
