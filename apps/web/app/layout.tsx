import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { AuthNav } from "@/components/auth-nav";
import "./globals.css";

export const metadata: Metadata = {
  title: "Retro Atlas",
  description:
    "Filter incidents and learn from historical failures. Turn real postmortems into structured knowledge and replay simulations.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
        <link
          href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap"
          rel="stylesheet"
        />
      </head>
      <body>
        <div className="max-w-[1500px] mx-auto p-5">
          <header className="grid grid-cols-[1.2fr_2fr_auto] gap-4 items-center mb-4">
            <Link href="/" className="flex gap-3 items-center no-underline">
              <span
                aria-hidden
                className="block w-5 h-5 rounded-full"
                style={{
                  background: "linear-gradient(130deg,#ff7c43,#f2491f 70%)",
                  boxShadow: "0 0 0 5px rgba(242,73,31,0.18)",
                }}
              />
              <span>
                <h1 className="m-0 text-[1.12rem] font-semibold">Retro Atlas</h1>
                <p className="m-0 text-muted text-[0.84rem]">
                  Filter incidents and learn from historical failures
                </p>
              </span>
            </Link>
            <div className="w-full" />
            <div className="flex gap-2 items-center justify-end">
              <Suspense fallback={null}>
                <AuthNav />
              </Suspense>
            </div>
          </header>
          {children}
        </div>
      </body>
    </html>
  );
}
