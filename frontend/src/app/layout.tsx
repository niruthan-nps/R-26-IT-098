import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import Sidebar from "@/components/Sidebar";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "NexusInv - Inventory Prediction",
  description: "AI-powered inventory forecasting and management",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark h-full antialiased selection:bg-indigo-500/30">
      <body className={`${inter.className} min-h-full flex bg-slate-950 text-slate-200 overflow-hidden`}>
        <Sidebar />
        <main className="flex-1 flex flex-col h-screen overflow-y-auto bg-[#0a0f1a]">
          {children}
        </main>
      </body>
    </html>
  );
}
