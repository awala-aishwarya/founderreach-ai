import { useState } from "react";
import type { FormEvent } from "react";

import { Link, useNavigate } from "react-router-dom";

import {
  Rocket,
  ArrowRight,
  Eye,
  EyeOff,
  Loader2,
  Sparkles,
} from "lucide-react";

import toast from "react-hot-toast";

import { useAuth } from "../context/AuthContext";
import { getErrorMessage } from "../services/api";

export default function LoginPage() {
  const { login, demoLogin } = useAuth();

  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);

  async function handleLogin(event: FormEvent) {
    event.preventDefault();

    setBusy(true);

    try {
      await login(email, password);

      toast.success("Welcome back!");

      navigate("/dashboard");
    } catch (error) {
      toast.error(getErrorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  async function handleDemo() {
    setBusy(true);

    try {
      await demoLogin();

      navigate("/dashboard");
    } catch (error) {
      toast.error(getErrorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex min-h-screen bg-slate-50">
      <aside className="hidden w-[45%] flex-col justify-between bg-slate-950 p-12 text-white lg:flex">
        <Link to="/" className="flex items-center gap-3 text-xl font-bold">
          <Rocket className="text-indigo-400" />
          FounderReach AI
        </Link>

        <div>
          <Sparkles size={42} className="mb-6 text-indigo-400" />

          <h1 className="text-5xl font-bold leading-tight">
            Great opportunities begin with the right connection.
          </h1>

          <p className="mt-6 text-lg leading-8 text-slate-400">
            Your intelligent workspace for discovering
            founders and building professional relationships.
          </p>
        </div>

        <p className="text-sm text-slate-500">
          Discover. Connect. Grow.
        </p>
      </aside>

      <main className="flex flex-1 items-center justify-center p-6">
        <div className="w-full max-w-md">
          <Link
            to="/"
            className="mb-8 flex items-center gap-2 text-sm font-medium text-indigo-600"
          >
            <Rocket size={20} />
            FounderReach AI
          </Link>

          <h2 className="text-3xl font-bold">
            Welcome back
          </h2>

          <p className="mt-2 text-slate-500">
            Sign in to your outreach workspace.
          </p>

          <form
            onSubmit={handleLogin}
            className="mt-8 space-y-5"
          >
            <div>
              <label htmlFor="email" className="field-label">
                Email address
              </label>

              <input
                id="email"
                type="email"
                required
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
                  type={showPassword ? "text" : "password"}
                  required
                  autoComplete="current-password"
                  className="input-field pr-12"
                  placeholder="Enter your password"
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

            <button
              disabled={busy}
              type="submit"
              className="btn-primary w-full"
            >
              {busy ? (
                <Loader2 size={18} className="animate-spin" />
              ) : (
                <>
                  Sign in
                  <ArrowRight size={18} />
                </>
              )}
            </button>
          </form>

          <div className="my-6 flex items-center gap-4">
            <div className="h-px flex-1 bg-slate-200" />
            <span className="text-xs text-slate-400">OR</span>
            <div className="h-px flex-1 bg-slate-200" />
          </div>

          <button
            onClick={handleDemo}
            disabled={busy}
            className="btn-secondary w-full"
          >
            <Sparkles size={18} />
            Continue with demo
          </button>

          <p className="mt-7 text-center text-sm text-slate-500">
            Don't have an account?{" "}
            <Link
              to="/register"
              className="font-semibold text-indigo-600"
            >
              Create account
            </Link>
          </p>
        </div>
      </main>
    </div>
  );
}