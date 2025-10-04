import React from 'react';
import { useQuery } from '@tanstack/react-query';

interface AnalyticsStats {
  total_notes: number;
  total_ideas: number;
  total_connections: number;
}

interface AnalyticsResponse {
  system_stats: AnalyticsStats;
}

async function fetchAnalytics(): Promise<AnalyticsResponse> {
  const res = await fetch('http://localhost:8000/api/v1/analytics/overview');
  if (!res.ok) {
    throw new Error('Network response was not ok');
  }
  return res.json();
}

export default function Dashboard() {
  const { data, isLoading, error } = useQuery<AnalyticsResponse, Error>({
    queryKey: ['analytics'],
    queryFn: fetchAnalytics,
  });

  if (isLoading) {
    return <div className="text-center p-8">Loading analytics...</div>;
  }

  if (error) {
    return <div className="text-red-500 text-center p-8">Error loading analytics!</div>;
  }

  const stats = data?.system_stats;

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">Total Notes</h2>
        <p className="text-3xl">{stats?.total_notes}</p>
      </div>
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">Total Ideas</h2>
        <p className="text-3xl">{stats?.total_ideas}</p>
      </div>
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">Total Connections</h2>
        <p className="text-3xl">{stats?.total_connections}</p>
      </div>
    </div>
  );
}
