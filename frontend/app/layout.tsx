import type { Metadata } from "next";
import { ClerkProvider } from "@clerk/nextjs";
import { Toaster } from "sonner";
import { Header } from "@/components/header";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "CineMate",
  description: "AI-powered movie intelligence platform",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <ClerkProvider>
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} antialiased`}
      suppressHydrationWarning
    >
      <body
        className="flex min-h-screen flex-col bg-neutral-950 text-neutral-100"
        suppressHydrationWarning
      >
        <Header />
        {children}
        <Toaster
          theme="dark"
          position="bottom-right"
          richColors
          closeButton
          toastOptions={{
            classNames: {
              toast:
                "bg-neutral-900 border border-neutral-800 text-neutral-100 rounded-xl shadow-2xl shadow-black/40",
              title: "text-white font-medium",
              description: "text-neutral-400",
              actionButton:
                "bg-indigo-600 text-white rounded-lg hover:bg-indigo-500",
              cancelButton:
                "bg-neutral-800 text-neutral-300 rounded-lg hover:bg-neutral-700",
              closeButton:
                "bg-neutral-800 border-neutral-700 text-neutral-400 hover:text-white",
            },
          }}
        />
      </body>
    </html>
    </ClerkProvider>
  );
}
