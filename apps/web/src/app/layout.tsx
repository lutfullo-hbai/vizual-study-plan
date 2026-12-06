import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Visual Academy",
  description: "Interaktiv AI muhandislik platformasi",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="uz">
      <body>{children}</body>
    </html>
  );
}
