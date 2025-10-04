import React from 'react';
import { Sun, Moon } from 'lucide-react';

interface HeaderProps {
  darkMode: boolean;
  toggleDarkMode: () => void;
}

export default function Header({ darkMode, toggleDarkMode }: HeaderProps) {
  return (
    <header className="flex items-center justify-between bg-white dark:bg-gray-800 px-6 py-3 shadow">
      <h1 className="text-xl font-semibold">Second Brain Dashboard</h1>
      <button
        onClick={toggleDarkMode}
        aria-label="Toggle Dark Mode"
        className="text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white focus:outline-none"
      >
        {darkMode ? <Sun size={20} /> : <Moon size={20} />}
      </button>
    </header>
  );
}
