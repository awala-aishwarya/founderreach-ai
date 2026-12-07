import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import {
  User,
  Sun,
  Moon,
  ShieldCheck,
  Mail,
  Database,
  Trash2,
  LogOut,
  Save,
  CheckCircle2,
  AlertTriangle,
  FileText,
  Lock,
  FlaskConical,
} from "lucide-react";

import toast from "react-hot-toast";

import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";

import api, { getErrorMessage } from "../services/api";

interface DeliveryConfiguration {
  test_mode: boolean;
  test_recipient_configured: boolean;
  smtp_configured: boolean;
  founder_delivery_enabled: boolean;
  demo_simulation_available: boolean;
}

export default function SettingsPage() {
  const { user, logout, refreshUser } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const navigate = useNavigate();

  const [name, setName] = useState(
    user?.first_name || ""
  );

  const [configuration, setConfiguration] =
    useState<DeliveryConfiguration | null>(null);

  const [hasResume, setHasResume] = useState(false);
  const [busy, setBusy] = useState(false);
  const [loadError, setLoadError] = useState("");

  const [showDelete, setShowDelete] = useState(false);
  const [password, setPassword] = useState("");
  const [confirmed, setConfirmed] = useState(false);

  useEffect(() => {
    async function loadSettings() {
      try {
        const [delivery, profile] = await Promise.all([
          api.get("/outreach/configuration"),
          api.get("/profile/status"),
        ]);

        setConfiguration(delivery.data);
        setHasResume(profile.data.has_resume);
      } catch (err) {
        setLoadError(getErrorMessage(err));
      }
    }

    void loadSettings();
  }, []);

  useEffect(() => {
    setName(user?.first_name || "");
  }, [user?.first_name]);

  async function saveAccount() {
    if (!name.trim()) {
      toast.error("Please enter your name.");
      return;
    }

    setBusy(true);

    try {
      await api.patch("/auth/me", {
        first_name: name.trim(),
      });

      await refreshUser();

      toast.success("Account updated successfully.");
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  async function removeResume() {
    if (
      !window.confirm(
        "Remove your uploaded resume? Your saved professional profile will be retained."
      )
    ) return;

    setBusy(true);

    try {
      await api.delete("/profile/resume");

      setHasResume(false);

      toast.success("Resume removed successfully.");
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  function signOut() {
    logout();
    navigate("/");
    toast.success("Signed out successfully.");
  }

  async function deleteAccount() {
    if (!confirmed) {
      toast.error("Please confirm account deletion.");
      return;
    }

    if (!user?.is_demo && !password) {
      toast.error("Enter your account password.");
      return;
    }

    setBusy(true);

    try {
      await api.delete("/auth/me", {
        data: {
          confirm: true,
          ...(user?.is_demo ? {} : { password }),
        },
      });

      setPassword("");
      logout();
      navigate("/");

      toast.success("Account deleted successfully.");
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  if (!user) return null;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold">
          Settings
        </h2>

        <p className="mt-2 text-sm text-slate-500">
          Manage your account, preferences, privacy
          and outreach configuration.
        </p>
      </div>

      {loadError && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-600">
          {loadError}
        </div>
      )}

      {/* Account information */}

      <section className="surface-card">
        <div className="flex items-center gap-2">
          <User size={20} className="text-indigo-600" />

          <h3 className="text-lg font-semibold">
            Account information
          </h3>
        </div>

        <p className="mt-2 text-sm text-slate-500">
          Manage your FounderReach AI account details.
        </p>

        <div className="mt-6 flex items-center gap-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-indigo-100 text-2xl font-bold text-indigo-600 dark:bg-indigo-500/20">
            {user.first_name.charAt(0).toUpperCase()}
          </div>

          <div>
            <p className="font-semibold">
              {user.first_name}
            </p>

            <p className="text-sm text-slate-500">
              {user.is_demo
                ? "Demo account"
                : "Registered account"}
            </p>
          </div>
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-2">
          <div>
            <label className="field-label">
              First name
            </label>

            <input
              className="input-field"
              value={name}
              maxLength={100}
              onChange={(event) =>
                setName(event.target.value)
              }
            />
          </div>

          <div>
            <label className="field-label">
              Email address
            </label>

            <input
              className="input-field"
              value={user.email}
              readOnly
            />

            <p className="mt-1 text-xs text-slate-500">
              Your account email cannot be changed here.
            </p>
          </div>
        </div>

        <div className="mt-5 flex justify-end">
          <button
            className="btn-primary"
            onClick={saveAccount}
            disabled={
              busy ||
              name.trim() === user.first_name ||
              !name.trim()
            }
          >
            <Save size={16} />
            Save changes
          </button>
        </div>
      </section>

      {/* Appearance */}

      <section className="surface-card">
        <div className="flex items-center gap-2">
          <Sun size={20} className="text-indigo-600" />

          <h3 className="text-lg font-semibold">
            Appearance
          </h3>
        </div>

        <p className="mt-2 text-sm text-slate-500">
          Choose your preferred workspace appearance.
        </p>

        <div className="mt-5 grid gap-4 sm:grid-cols-2">
          <button
            onClick={() => {
              if (theme !== "light") toggleTheme();
            }}
            className={`rounded-xl border p-5 text-left transition ${
              theme === "light"
                ? "border-indigo-500 ring-2 ring-indigo-500/20"
                : "border-slate-200 dark:border-slate-700"
            }`}
          >
            <div className="flex items-center justify-between">
              <Sun size={24} className="text-amber-500" />

              {theme === "light" && (
                <CheckCircle2
                  size={20}
                  className="text-indigo-600"
                />
              )}
            </div>

            <div className="mt-4 rounded-lg border border-slate-200 bg-slate-100 p-3">
              <div className="mb-2 h-2 w-16 rounded bg-indigo-400" />
              <div className="h-12 rounded bg-white" />
              <div className="mt-2 h-3 rounded bg-slate-200" />
            </div>

            <p className="mt-4 font-semibold">
              Light mode
            </p>
          </button>

          <button
            onClick={() => {
              if (theme !== "dark") toggleTheme();
            }}
            className={`rounded-xl border p-5 text-left transition ${
              theme === "dark"
                ? "border-indigo-500 ring-2 ring-indigo-500/20"
                : "border-slate-200 dark:border-slate-700"
            }`}
          >
            <div className="flex items-center justify-between">
              <Moon size={24} className="text-indigo-500" />

              {theme === "dark" && (
                <CheckCircle2
                  size={20}
                  className="text-indigo-600"
                />
              )}
            </div>

            <div className="mt-4 rounded-lg border border-slate-700 bg-slate-950 p-3">
              <div className="mb-2 h-2 w-16 rounded bg-indigo-400" />
              <div className="h-12 rounded bg-slate-800" />
              <div className="mt-2 h-3 rounded bg-slate-700" />
            </div>

            <p className="mt-4 font-semibold">
              Dark mode
            </p>
          </button>
        </div>

        <p className="mt-4 text-xs text-slate-500">
          Appearance preferences are saved in this browser.
        </p>
      </section>

      {/* Email configuration */}

      <section className="surface-card">
        <div className="flex items-center gap-2">
          <Mail size={20} className="text-indigo-600" />

          <h3 className="text-lg font-semibold">
            Email delivery configuration
          </h3>
        </div>

        <p className="mt-2 text-sm text-slate-500">
          Review the current delivery environment.
        </p>

        {configuration ? (
          <div className="mt-5 divide-y divide-slate-200 dark:divide-slate-700">
            {[
              {
                label: "Safe test mode",
                value: configuration.test_mode
                  ? "Enabled"
                  : "Disabled",
                good: configuration.test_mode,
              },
              {
                label: "SMTP configuration",
                value: configuration.smtp_configured
                  ? "Configured"
                  : "Not configured",
                good: configuration.smtp_configured,
              },
              {
                label: "Test recipient",
                value:
                  configuration.test_recipient_configured
                    ? "Configured"
                    : "Not configured",
                good:
                  configuration.test_recipient_configured,
              },
              {
                label: "Demo simulation",
                value:
                  configuration.demo_simulation_available
                    ? "Available"
                    : "Unavailable",
                good:
                  configuration.demo_simulation_available,
              },
              {
                label: "Actual founder delivery",
                value:
                  configuration.founder_delivery_enabled
                    ? "Enabled"
                    : "Disabled",
                good:
                  !configuration.founder_delivery_enabled,
              },
            ].map((item) => (
              <div
                key={item.label}
                className="flex items-center justify-between gap-3 py-4"
              >
                <span className="text-sm">
                  {item.label}
                </span>

                <span
                  className={`rounded-full px-3 py-1 text-xs font-medium ${
                    item.good
                      ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-500/10 dark:text-emerald-400"
                      : "bg-amber-50 text-amber-700 dark:bg-amber-500/10 dark:text-amber-400"
                  }`}
                >
                  {item.value}
                </span>
              </div>
            ))}
          </div>
        ) : (
          <p className="mt-5 text-sm text-slate-500">
            Delivery configuration is not available yet.
          </p>
        )}

        <div className="mt-4 flex gap-3 rounded-xl border border-emerald-200 bg-emerald-50 p-4 dark:border-emerald-900 dark:bg-emerald-500/10">
          <ShieldCheck
            size={21}
            className="shrink-0 text-emerald-600"
          />

          <div>
            <p className="text-sm font-semibold text-emerald-700 dark:text-emerald-400">
              Responsible outreach
            </p>

            <p className="mt-1 text-xs leading-6 text-emerald-700 dark:text-emerald-400">
              Actual founder delivery is disabled by design.
              Test delivery requires a configured test
              recipient. Demo mode simulates delivery
              without sending real emails.
            </p>
          </div>
        </div>
      </section>

      {/* Privacy */}

      <section className="surface-card">
        <div className="flex items-center gap-2">
          <Database
            size={20}
            className="text-indigo-600"
          />

          <h3 className="text-lg font-semibold">
            Privacy and data management
          </h3>
        </div>

        <div className="mt-5 grid gap-4 md:grid-cols-2">
          <div className="rounded-xl border border-slate-200 p-4 dark:border-slate-700">
            <Lock
              size={20}
              className="text-indigo-600"
            />

            <h4 className="mt-3 text-sm font-semibold">
              Local AI processing
            </h4>

            <p className="mt-2 text-xs leading-6 text-slate-500">
              Resume extraction and semantic matching
              use locally running NLP and embedding
              models. Personalized drafts use available
              profile and company information.
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 p-4 dark:border-slate-700">
            <FileText
              size={20}
              className="text-indigo-600"
            />

            <h4 className="mt-3 text-sm font-semibold">
              Resume storage
            </h4>

            <p className="mt-2 text-xs leading-6 text-slate-500">
              {hasResume
                ? "An uploaded resume is stored for your account."
                : "No uploaded resume is currently stored."}
            </p>

            <button
              className="btn-secondary mt-3"
              disabled={!hasResume || busy}
              onClick={removeResume}
            >
              <Trash2 size={15} />
              Remove resume
            </button>
          </div>
        </div>

        {user.is_demo && (
          <div className="mt-4 flex gap-3 rounded-xl bg-indigo-50 p-4 dark:bg-indigo-500/10">
            <FlaskConical
              size={20}
              className="shrink-0 text-indigo-600"
            />

            <p className="text-xs leading-6 text-indigo-700 dark:text-indigo-300">
              You are using a demo account. Resume uploads
              and real email delivery are unavailable.
              Demo profile information and interactions
              are intended for product evaluation.
            </p>
          </div>
        )}
      </section>

      {/* Session management */}

      <section className="surface-card">
        <h3 className="text-lg font-semibold">
          Session management
        </h3>

        <div className="mt-4 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-sm font-medium">
              Sign out of your account
            </p>

            <p className="mt-1 text-xs text-slate-500">
              End your current browser session.
            </p>
          </div>

          <button
            className="btn-secondary"
            onClick={signOut}
          >
            <LogOut size={17} />
            Sign out
          </button>
        </div>
      </section>

      {/* Danger zone */}

      <section className="surface-card border-red-200 dark:border-red-900">
        <div className="flex items-center gap-2 text-red-600">
          <AlertTriangle size={20} />

          <h3 className="text-lg font-semibold">
            Danger zone
          </h3>
        </div>

        <div className="mt-4 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-sm font-semibold">
              Delete account
            </p>

            <p className="mt-1 max-w-xl text-xs leading-6 text-slate-500">
              Permanently delete your account, candidate
              profile, saved drafts, outreach records
              and associated personal data.
            </p>
          </div>

          <button
            className="flex items-center gap-2 rounded-lg border border-red-300 px-4 py-2 text-sm font-medium text-red-600 hover:bg-red-50 dark:border-red-800 dark:hover:bg-red-500/10"
            onClick={() => {
              setConfirmed(false);
              setPassword("");
              setShowDelete(true);
            }}
          >
            <Trash2 size={16} />
            Delete account
          </button>
        </div>
      </section>

      <footer className="pb-4 text-center text-xs text-slate-500">
        FounderReach AI · Version 1.0.0 · Discover.
        Connect. Grow.
      </footer>

      {/* Account deletion confirmation */}

      {showDelete && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4 backdrop-blur-sm">
          <div
            role="dialog"
            aria-modal="true"
            aria-label="Delete account confirmation"
            className="surface-card w-full max-w-md shadow-2xl"
          >
            <AlertTriangle
              size={32}
              className="text-red-600"
            />

            <h3 className="mt-4 text-xl font-bold">
              Delete your account?
            </h3>

            <p className="mt-2 text-sm leading-6 text-slate-500">
              This action is permanent and cannot be
              undone. Your saved account data will be
              removed.
            </p>

            {!user.is_demo && (
              <div className="mt-5">
                <label className="field-label">
                  Confirm your password
                </label>

                <input
                  type="password"
                  className="input-field"
                  value={password}
                  maxLength={128}
                  autoComplete="current-password"
                  onChange={(event) =>
                    setPassword(event.target.value)
                  }
                />
              </div>
            )}

            <label className="mt-5 flex items-start gap-3 text-sm">
              <input
                type="checkbox"
                className="mt-1 accent-red-600"
                checked={confirmed}
                onChange={(event) =>
                  setConfirmed(event.target.checked)
                }
              />

              I understand that my account and its
              associated data will be permanently deleted.
            </label>

            <div className="mt-6 flex justify-end gap-3">
              <button
                className="btn-secondary"
                disabled={busy}
                onClick={() => {
                  setShowDelete(false);
                  setPassword("");
                }}
              >
                Cancel
              </button>

              <button
                className="rounded-lg bg-red-600 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
                disabled={
                  busy ||
                  !confirmed ||
                  (!user.is_demo && !password)
                }
                onClick={deleteAccount}
              >
                {busy
                  ? "Deleting..."
                  : "Permanently delete"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}