import { useState } from "react";
import type { FormEvent } from "react";

import { Link, useNavigate } from "react-router-dom";

import {
  Rocket,
  ArrowRight,
  Eye,
  EyeOff,
  Loader2,
  ShieldCheck,
  CheckCircle2,
} from "lucide-react";

import toast from "react-hot-toast";

import { useAuth } from "../context/AuthContext";
import { getErrorMessage } from "../services/api";

export default function RegisterPage() {
  const { register } = useAuth();

  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [consent, setConsent] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);

  async function handleRegister(event: FormEvent) {
    event.preventDefault();

    if (password.length < 12) {
      toast.error("Use at least 12 characters for your password.");
      return;
    }

    if (password !== confirmPassword) {
      toast.error("Passwords do not match.");
      return;
    }

    if (!consent) {
      toast.error("Please review and accept the data processing notice.");
      return;
    }

    setBusy(true);

    try {
      await register(name.trim(), email, password);

      toast.success("Your account is ready!");

      navigate("/profile");
    } catch (error) {
      toast.error(getErrorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex min-h-screen bg-slate-50">
      <aside className="hidden w-[42%] flex-col justify-between bg-slate-950 p-12 text-white lg:flex">
        <Link to="/" className="flex items-center gap-3 text-xl font-bold">
          <Rocket className="text-indigo-400" />
          FounderReach AI
        </Link>

        <div>
          <h1 className="text-5xl font-bold leading-tight">
            Build your next professional connection.
          </h1>

          <div className="mt-9 space-y-5">
            {[
              "Create your intelligent candidate profile",
              "Discover relevant Indian startup founders",
              "Understand your matching evidence",
              "Generate and review personalized emails",
              "Track conversations and opportunities",
            ].map((item) => (
              <div
                key={item}
                className="flex items-center gap-3 text-slate-300"
              >
                <CheckCircle2 size={21} className="shrink-0 text-emerald-400" />
                {item}
              </div>
            ))}
          </div>
        </div>

        <p className="text-sm text-slate-500">
          Your profile. Your outreach. Your control.
        </p>
      </aside>

      <main className="flex flex-1 items-center justify-center p-6 py-12">
        <div className="w-full max-w-md">
          <Link
            to="/"
            className="mb-6 flex items-center gap-2 text-sm font-medium text-indigo-600"
          >
            <Rocket size={20} />
            FounderReach AI
          </Link>

          <h2 className="text-3xl font-bold">
            Create your account
          </h2>

          <p className="mt-2 text-slate-500">
            Start discovering relevant opportunities.
          </p>

          <form
            onSubmit={handleRegister}
            className="mt-7 space-y-4"
          >
            <div>
              <label htmlFor="name" className="field-label">
                First name
              </label>

              <input
                id="name"
                required
                maxLength={100}
                autoComplete="given-name"
                className="input-field"
                placeholder="Your first name"
                value={name}
                onChange={(event) => setName(event.target.value)}
              />
            </div>

            <div>
              <label htmlFor="email" className="field-label">
                Email address
              </label>

              <input
                id="email"
                required
                type="email"
                autoComplete="email"
                className="input-field"
                placeholder="you@example.com"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
              />
            </div>

            <div>
              <label htmlFor="password" className="field-label">
                Password
              </label>

              <div className="relative">
                <input
                  id="password"
                  required
                  minLength={12}
                  maxLength={128}
                  type={showPassword ? "text" : "password"}
                  autoComplete="new-password"
                  className="input-field pr-12"
                  placeholder="At least 12 characters"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                />

                <button
                  type="button"
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-3.5 text-slate-400"
                >
                  {showPassword ? <EyeOff size={19} /> : <Eye size={19} />}
                </button>
              </div>
            </div>

            <div>
              <label htmlFor="confirmPassword" className="field-label">
                Confirm password
              </label>

              <input
                id="confirmPassword"
                required
                type={showPassword ? "text" : "password"}
                autoComplete="new-password"
                className="input-field"
                placeholder="Repeat your password"
                value={confirmPassword}
                onChange={(event) => setConfirmPassword(event.target.value)}
              />
            </div>

            <div className="rounded-xl border border-indigo-100 bg-indigo-50 p-4">
              <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-indigo-700">
                <ShieldCheck size={18} />
                Data processing notice
              </div>

              <p className="text-xs leading-6 text-slate-600">
                Your account, profile, uploaded resume and
                outreach records are stored by this application
                to provide matching and personalization.
                Resume processing uses local NLP tools.
                Email delivery is restricted to test mode.
                You can request account deletion through
                the application.
              </p>

              <label className="mt-3 flex items-start gap-3 text-xs leading-5 text-slate-700">
                <input
                  type="checkbox"
                  required
                  checked={consent}
                  onChange={(event) => setConsent(event.target.checked)}
                  className="mt-1 h-4 w-4 shrink-0 accent-indigo-600"
                />

                I agree to the processing of my information
                for the stated application features.
              </label>
            </div>

            <button
              type="submit"
              disabled={busy || !consent}
              className="btn-primary w-full"
            >
              {busy ? (
                <Loader2 size={18} className="animate-spin" />
              ) : (
                <>
                  Create account
                  <ArrowRight size={18} />
                </>
              )}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-slate-500">
            Already have an account?{" "}
            <Link
              to="/login"
              className="font-semibold text-indigo-600"
            >
              Sign in
            </Link>
          </p>
        </div>
      </main>
    </div>
  );
}