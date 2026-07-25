import '@/styles/globals.css';
import { TopNav } from '@/components/top-nav';

export const metadata = {
  title: 'Sentinel.AI | UEBA Behavioral Anomaly Detection System',
  description: 'AI-Powered Behavioral Anomaly Detection & SOC Analyst Explainability Engine',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-background text-gray-100 antialiased">
        <TopNav />
        <main className="container mx-auto px-6 py-6 max-w-[1600px]">
          {children}
        </main>
      </body>
    </html>
  );
}
