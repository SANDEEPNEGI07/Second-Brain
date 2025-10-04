import React from 'react';
import { Home, BarChart2, FileText, Sliders } from 'lucide-react';

export default function Sidebar() {
  const menuItems = [
    { icon: <Home size={20} />, label: 'Dashboard' },
    { icon: <BarChart2 size={20} />, label: 'Analytics' },
    { icon: <FileText size={20} />, label: 'Notes' },
    { icon: <Sliders size={20} />, label: 'Settings' },
  ];

  return (
    <aside className="w-20 bg-gray-800 dark:bg-gray-800 flex flex-col items-center py-6 space-y-6">
      {menuItems.map(({ icon, label }) => (
        <button
          key={label}
          title={label}
          className="text-gray-400 hover:text-white focus:outline-none"
        >
          {icon}
        </button>
      ))}
    </aside>
  );
}
