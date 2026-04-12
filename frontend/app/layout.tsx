import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "The Context Window",
  description: "Weekly AI intelligence report — newsletter, podcast, and PDF",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="bg-[#0f0f0f] text-gray-100 antialiased">{children}</body>
    </html>
  );
}
