import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'NoShowGuard',
  description: 'PT 노쇼 감소 웹앱',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body>{children}</body>
    </html>
  );
}
