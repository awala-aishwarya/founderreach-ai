import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Rocket,
  ArrowRight,
  Sparkles,
  Users,
  Mail,
  ShieldCheck,
  Target,
  FileText,
  Workflow,
  CheckCircle2,
  Loader2,
  Globe2,
} from "lucide-react";

import toast from "react-hot-toast";

import { useAuth } from "../context/AuthContext";
import { getErrorMessage } from "../services/api";

const features = [
  {
    icon: Users,
    title: "Discover Indian startups",
    description:
      "Explore founder profiles and startup information from a curated dataset.",
  },
  {
    icon: Target,
    title: "Intelligent matching",
    description:
      "Find relevant founders using semantic similarity, skills, interests and career preferences.",
  },
  {
    icon: Mail,
    title: "Personalized outreach",
    description:
      "Generate relevant email drafts grounded in your profile and available company information.",
  },
  {
    icon: FileText,
    title: "Resume intelligence",
    description:
      "Extract your skills, education, experience and projects from your resume.",
  },
  {
    icon: ShieldCheck,
    title: "Responsible email discovery",
    description:
      "Review contact evidence and confidence indicators without inventing email addresses.",
  },
  {
    icon: Workflow,
    title: "Track every connection",
    description:
      "Organize conversations, follow-ups and opportunities in your outreach pipeline.",
  },
];

export default function LandingPage() {
  const { user, demoLogin } = useAuth();

  const navigate = useNavigate();

  const [busy, setBusy] = useState(false);

  async function launchDemo() {
    if (user) {
      navigate("/dashboard");
      return;
    }

    setBusy(true);

    try {
      await demoLogin();

      toast.success("Welcome to FounderReach AI");

      navigate("/dashboard");
    } catch (error) {
      toast.error(getErrorMessage(error));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <header className="border-b border-white/10">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">
          <Link to="/" className="flex items-center gap-3">
            <div className="rounded-xl bg-indigo-600 p-2.5">
              <Rocket size={22} />
            </div>

            <span className="text-xl font-bold">
              FounderReach
              <span className="text-indigo-400"> AI</span>
            </span>
          </Link>

          <nav className="flex items-center gap-4">
            <Link
              to="/login"
              className="hidden text-sm text-slate-300 hover:text-white sm:block"
            >
              Sign in
            </Link>

            <Link to="/register" className="btn-primary">
              Get started
              <ArrowRight size={16} />
            </Link>
          </nav>
        </div>
      </header>

      <main>
        <section className="relative overflow-hidden px-6 py-24 lg:py-32">
          <div className="absolute left-1/2 top-0 h-96 w-96 -translate-x-1/2 rounded-full bg-indigo-600/20 blur-[120px]" />

          <div className="relative mx-auto max-w-5xl text-center">
            <div className="mb-8 inline-flex items-center gap-2 rounded-full border border-indigo-400/30 bg-indigo-500/10 px-4 py-2 text-sm text-indigo-300">
              <Sparkles size={16} />
              AI-powered networking for India's startup ecosystem
            </div>

            <h1 className="text-5xl font-bold leading-tight tracking-tight md:text-7xl">
              Your next opportunity
              <br />
              starts with a{" "}
              <span className="bg-gradient-to-r from-indigo-400 to-violet-400 bg-clip-text text-transparent">
                conversation.
              </span>
            </h1>

            <p className="mx-auto mt-7 max-w-2xl text-lg leading-8 text-slate-400">
              Discover relevant startup founders, understand
              why they match your background, and create
              personalized outreach that makes every
              introduction more meaningful.
            </p>

            <div className="mt-10 flex flex-wrap justify-center gap-4">
              <Link to="/register" className="btn-primary">
                Start exploring
                <ArrowRight size={18} />
              </Link>

              <button
                onClick={launchDemo}
                disabled={busy}
                className="inline-flex items-center gap-2 rounded-xl border border-white/20 bg-white/5 px-6 py-3 font-semibold hover:bg-white/10"
              >
                {busy ? (
                  <Loader2 size={18} className="animate-spin" />
                ) : (
                  <Sparkles size={18} />
                )}
                Try interactive demo
              </button>
            </div>

            <div className="mt-8 flex flex-wrap justify-center gap-5 text-sm text-slate-400">
              <span className="flex items-center gap-2">
                <CheckCircle2 size={16} className="text-emerald-400" />
                No paid AI API required
              </span>

              <span className="flex items-center gap-2">
                <CheckCircle2 size={16} className="text-emerald-400" />
                Human-reviewed drafts
              </span>

              <span className="flex items-center gap-2">
                <CheckCircle2 size={16} className="text-emerald-400" />
                Safe test delivery
              </span>
            </div>
          </div>
        </section>

        <section className="mx-auto max-w-7xl px-6 pb-24">
          <div className="mb-12 text-center">
            <p className="text-sm font-semibold uppercase tracking-widest text-indigo-400">
              Your networking workspace
            </p>

            <h2 className="mt-3 text-3xl font-bold md:text-4xl">
              From discovery to meaningful connections
            </h2>
          </div>

          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {features.map((feature) => (
              <article
                key={feature.title}
                className="rounded-2xl border border-white/10 bg-white/[0.03] p-7 hover:border-indigo-500/50 hover:bg-white/[0.06]"
              >
                <div className="mb-5 inline-flex rounded-xl bg-indigo-500/15 p-3 text-indigo-400">
                  <feature.icon size={25} />
                </div>

                <h3 className="text-lg font-semibold">
                  {feature.title}
                </h3>

                <p className="mt-3 text-sm leading-7 text-slate-400">
                  {feature.description}
                </p>
              </article>
            ))}
          </div>
        </section>

        <section className="border-y border-white/10 bg-indigo-500/5 px-6 py-16 text-center">
          <Globe2 className="mx-auto mb-5 text-indigo-400" size={36} />

          <h2 className="text-3xl font-bold">
            Built for India's startup ecosystem
          </h2>

          <p className="mx-auto mt-4 max-w-xl text-slate-400">
            Discover opportunities based on relevance,
            not just company popularity. Review the
            evidence behind every recommendation.
          </p>

          <button
            onClick={launchDemo}
            disabled={busy}
            className="btn-primary mt-7"
          >
            Explore the workspace
            <ArrowRight size={18} />
          </button>
        </section>
      </main>

      <footer className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-8 text-sm text-slate-500">
        <span>FounderReach AI · Discover. Connect. Grow.</span>
        <span>Responsible, evidence-grounded outreach.</span>
      </footer>
    </div>
  );
}