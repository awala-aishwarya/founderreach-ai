import { NavLink, Link } from "react-router-dom";

import {
  Rocket,
  LayoutDashboard,
  UserRound,
  Compass,
  Mail,
  Kanban,
  Settings,
  LogOut,
  X,
  ShieldCheck,
} from "lucide-react";

import { useAuth } from "../../context/AuthContext";

const navigation = [
  {
    label: "Overview",
    path: "/dashboard",
    icon: LayoutDashboard,
  },
  {
    label: "My profile",
    path: "/profile",
    icon: UserRound,
  },
  {
    label: "Discover founders",
    path: "/discover",
    icon: Compass,
  },
  {
    label: "Messages",
    path: "/messages",
    icon: Mail,
  },
  {
    label: "Pipeline",
    path: "/pipeline",
    icon: Kanban,
  },
  {
    label: "Settings",
    path: "/settings",
    icon: Settings,
  },
];

interface SidebarProps {
  open: boolean;
  onClose: () => void;
}

export default function Sidebar({
  open,
  onClose,
}: SidebarProps) {
  const { user, logout } = useAuth();

  return (
    <>
      {open && (
        <button
          aria-label="Close navigation"
          onClick={onClose}
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64
        flex-col bg-slate-950 text-slate-300
        transition-transform duration-200
        lg:translate-x-0
        ${open ? "translate-x-0" : "-translate-x-full"}`}
      >
        <div className="flex h-20 items-center justify-between px-5">
          <Link
            to="/dashboard"
            className="flex items-center gap-3"
            onClick={onClose}
          >
            <div className="rounded-xl bg-indigo-600 p-2.5 text-white">
              <Rocket size={22} />
            </div>

            <div>
              <p className="font-bold text-white">
                FounderReach
                <span className="text-indigo-400"> AI</span>
              </p>

              <p className="text-xs text-slate-500">
                Outreach workspace
              </p>
            </div>
          </Link>

          <button
            onClick={onClose}
            aria-label="Close sidebar"
            className="lg:hidden"
          >
            <X size={20} />
          </button>
        </div>

        <div className="px-4 py-5">
          <p className="mb-4 px-3 text-xs font-semibold uppercase tracking-widest text-slate-500">
            Workspace
          </p>

          <nav className="space-y-1.5">
            {navigation.map((item) => (
              <NavLink
                key={item.path}
                to={item.path}
                onClick={onClose}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-xl px-4 py-3
                  text-sm font-medium ${
                    isActive
                      ? "bg-indigo-600 text-white"
                      : "hover:bg-white/5 hover:text-white"
                  }`
                }
              >
                <item.icon size={19} />
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>

        <div className="mt-auto p-4">
          <div className="mb-5 rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4">
            <div className="flex items-center gap-2 text-sm font-medium text-emerald-400">
              <ShieldCheck size={17} />
              Safe outreach mode
            </div>

            <p className="mt-2 text-xs leading-5 text-slate-400">
              Founder delivery is disabled.
              Only test delivery and simulation are supported.
            </p>
          </div>

          <div className="flex items-center gap-3 border-t border-white/10 pt-4">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-indigo-500/20 font-bold text-indigo-300">
              {user?.first_name.charAt(0).toUpperCase()}
            </div>

            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-semibold text-white">
                {user?.first_name}
              </p>

              <p className="text-xs text-slate-500">
                {user?.is_demo
                  ? "Demo account"
                  : "Personal workspace"}
              </p>
            </div>

            <button
              onClick={logout}
              title="Sign out"
              aria-label="Sign out"
              className="rounded-lg p-2 hover:bg-white/10"
            >
              <LogOut size={18} />
            </button>
          </div>
        </div>
      </aside>
    </>
  );
}