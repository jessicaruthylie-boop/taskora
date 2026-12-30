import type { ReactNode } from "react";
import { GeistSans } from "geist/font/sans";
import { Ambient } from "@/components/ui";
import "./globals.css";

export const metadata = { title: "Taskora" };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={GeistSans.variable}>
      <body>
        <Ambient />
        {children}
      </body>
    </html>
  );
}
