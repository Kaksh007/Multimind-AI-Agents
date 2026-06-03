import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MultiMind AI",
  description: "Multi-agent research assistant with streaming citations",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
