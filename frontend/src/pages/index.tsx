import Head from 'next/head';
import Dashboard from '@/components/Dashboard/MainDashboard';

export default function Home() {
  return (
    <>
      <Head>
        <title>AgriSense - Dairy Farm Management Platform</title>
        <meta name="description" content="AI-Powered Dairy Farm Management & Predictive Analytics" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>
      <main>
        <Dashboard
          title="AgriSense Dashboard"
          description="AI-Powered Dairy Farm Management & Predictive Analytics Platform"
        />
      </main>
    </>
  );
}
