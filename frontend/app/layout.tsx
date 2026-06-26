import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Automation Platform",
  description: "Plugin-driven browser automation",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
