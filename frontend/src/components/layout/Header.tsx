import {
  Menu,
  Moon,
  Sun,
  FlaskConical,
  ShieldCheck,
} from "lucide-react";

import { useLocation } from "react-router-dom";

import { useAuth } from "../../context/AuthContext";
import { useTheme } from "../../context/ThemeContext";

const pageTitles: Record<string, string> = {
  "/dashboard": "Overview",
  "/profile": "My profile",
  "/discover": "Discover founders",
  "/messages": "Messages",
  "/pipeline": "Outreach pipeline",
  "/settings": "Settings",
};

export default function Header({
  onMenuClick,
}: {
  onMenuClick: () => void;
}) {
  const { user } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const location = useLocation();

  const title =
    pageTitles[location.pathname] ||
    "Founder details";

  return (
    <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-slate-200 bg-white/95 px-5 backdrop-blur dark:border-slate-800 dark:bg-slate-900/95 lg:px-8">
      <div className="flex items-center gap-4">
        <button
          onClick={onMenuClick}
          aria-label="Open navigation"
          className="rounded-lg p-2 hover:bg-slate-100 dark:hover:bg-slate-800 lg:hidden"
        >
          <Menu size={23} />
        </button>

        <div>
          <p className="text-xs text-slate-500">
            Workspace
          </p>

          <h1 className="text-lg font-semibold">
            {title}
          </h1>
        </div>
      </div>

      <div className="flex items-center gap-3">
        {user?.is_demo && (
          <span className="flex items-center gap-2 rounded-full bg-indigo-100 px-3 py-1.5 text-xs font-semibold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-300">
            <FlaskConical size={14} />
            Demo mode
          </span>
        )}

        <span className="hidden items-center gap-2 text-xs text-emerald-600 sm:flex">
          <ShieldCheck size={16} />
          Test mode
        </span>

        <button
          onClick={toggleTheme}
          aria-label="Toggle theme"
          title="Toggle theme"
          className="rounded-xl border border-slate-200 p-2.5 hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-800"
        >
          {theme === "light" ? (
            <Moon size={19} />
          ) : (
            <Sun size={19} />
          )}
        </button>
      </div>
    </header>
  );
}