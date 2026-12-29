import type { Metadata } from "next";
import localFont from "next/font/local";
import "./globals.css";

const inter = localFont({
  src: "./fonts/inter-tight.woff2",
  weight: "100 900",
  variable: "--inter-tight",
});

const playfair = localFont({
  src: "./fonts/playfair-display.woff2",
  weight: "400 900",
  variable: "--playfair-display",
});

export const metadata: Metadata = {
  title: "ReviewPilot",
  description: "AI-powered code reviews for public GitHub pull requests.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${inter.variable} ${playfair.variable} antialiased`}
    >
      <body className="bg-black font-sans text-white">{children}</body>
    </html>
  );
}
