import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ZERO — Demo Host Page",
  description: "Local preview host for the ZERO chat widget component.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ar" dir="rtl">
      <body className="font-sans antialiased">{children}</body>
    </html>
  );
}
