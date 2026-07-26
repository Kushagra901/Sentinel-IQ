import '@/styles/globals.css';
import { TopNav } from '@/components/top-nav';

export const metadata = {
  title: 'Sentinel.AI | UEBA Behavioral Anomaly Detection System',
  description: 'AI-Powered Behavioral Anomaly Detection & SOC Analyst Explainability Engine',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
      </head>
      <body className="min-h-screen bg-background text-slate-100 antialiased">
        <TopNav />
        <main className="mx-auto max-w-[1680px] px-6 py-8 lg:px-8">
          {children}
        </main>
      </body>
    </html>
  );
}
