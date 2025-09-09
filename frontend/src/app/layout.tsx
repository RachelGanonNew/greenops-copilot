import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { SessionProvider } from "@/components/providers/session-provider";
import { ThemeProvider } from "@/components/providers/theme-provider";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "GreenOps Copilot",
  description: "AI-powered GitHub repository optimization for cost and carbon efficiency",
  icons: {
    icon: "/favicon.ico",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${geistSans.variable} ${geistMono.variable} antialiased`}>
        <SessionProvider>
          <ThemeProvider
            attribute="class"
            defaultTheme="system"
            enableSystem
            disableTransitionOnChange
          >
            <nav className="p-4 border-b mb-6">
              <a href="/" className="mr-6 font-medium">Home</a>
              <a href="/dashboard" className="mr-6 font-medium">Dashboard</a>
              <a href="/greenops" className="font-semibold text-green-600 dark:text-green-400">GreenOps Copilot</a>
            </nav>
            {children}
          </ThemeProvider>
        </SessionProvider>
      </body>
    </html>
  );
}
