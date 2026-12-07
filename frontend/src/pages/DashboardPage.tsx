import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  Users,
  Building2,
  Mail,
  Kanban,
  ArrowRight,
  Sparkles,
  UserRound,
  Compass,
  RefreshCw,
  ShieldCheck,
  Activity,
} from "lucide-react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import { useAuth } from "../context/AuthContext";

import api, {
  getErrorMessage,
} from "../services/api";

import Loading from "../components/ui/Loading";
import EmptyState from "../components/ui/EmptyState";

import type {
  DashboardSummary,
  ProfileStatus,
} from "../types";

interface DashboardData {
  summary: DashboardSummary;
  profile: ProfileStatus;
  founders: number;
  startups: number;
  emailCoverage: number;
}

const stageLabels = [
  ["contacted", "Contacted"],
  ["replied", "Replied"],
  ["meeting_set", "Meeting set"],
  ["completed", "Completed"],
  ["opportunity", "Opportunity"],
] as const;

export default function DashboardPage() {
  const { user } = useAuth();

  const [data, setData] =
    useState<DashboardData | null>(null);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  async function loadDashboard() {
    setLoading(true);
    setError("");

    try {
      const [
        summary,
        profile,
        founders,
        startups,
        verification,
      ] = await Promise.all([
        api.get("/pipeline/summary"),
        api.get("/profile/status"),
        api.get("/founders?page_size=1"),
        api.get("/startups?page_size=1"),
        api.get("/email-verification/summary"),
      ]);

      setData({
        summary: summary.data,
        profile: profile.data,
        founders: founders.data.total,
        startups: startups.data.total,
        emailCoverage:
          verification.data.email_coverage,
      });
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadDashboard();
  }, []);

  if (loading) {
    return <Loading />;
  }

  if (error || !data) {
    return (
      <div className="surface-card">
        <EmptyState
          title="Unable to load dashboard"
          description={error || "Please try again."}
          action={
            <button
              onClick={loadDashboard}
              className="btn-primary"
            >
              <RefreshCw size={16} />
              Retry
            </button>
          }
        />
      </div>
    );
  }

  const stats = [
    {
      label: "Available founders",
      value: data.founders,
      icon: Users,
      color: "bg-indigo-100 text-indigo-600 dark:bg-indigo-500/15 dark:text-indigo-400",
      link: "/discover",
    },
    {
      label: "Indian startups",
      value: data.startups,
      icon: Building2,
      color: "bg-violet-100 text-violet-600 dark:bg-violet-500/15 dark:text-violet-400",
      link: "/discover",
    },
    {
      label: "Email drafts",
      value: data.summary.total_drafts,
      icon: Mail,
      color: "bg-blue-100 text-blue-600 dark:bg-blue-500/15 dark:text-blue-400",
      link: "/messages",
    },
    {
      label: "Tracked founders",
      value: data.summary.total_tracked,
      icon: Kanban,
      color: "bg-emerald-100 text-emerald-600 dark:bg-emerald-500/15 dark:text-emerald-400",
      link: "/pipeline",
    },
  ];

  const activityMap = new Map(
    data.summary.activity.map((item) => [
      item.date,
      item.count,
    ])
  );

  const activityDays = Array.from(
    { length: 84 },
    (_, index) => {
      const date = new Date();

      date.setUTCDate(
        date.getUTCDate() - (83 - index)
      );

      const key = date.toISOString().slice(0, 10);

      return {
        date: key,
        count: activityMap.get(key) || 0,
      };
    }
  );

  const chartData = stageLabels.map(
    ([key, label]) => ({
      name: label,
      count: data.summary.stage_counts[key] || 0,
    })
  );

  return (
    <div className="space-y-7">
      <section className="relative overflow-hidden rounded-3xl bg-slate-950 p-7 text-white lg:p-9">
        <div className="absolute right-0 top-0 h-64 w-64 rounded-full bg-indigo-600/25 blur-[90px]" />

        <div className="relative">
          <div className="mb-4 flex items-center gap-2 text-sm text-indigo-300">
            <Sparkles size={18} />
            Your intelligent outreach workspace
          </div>

          <h2 className="text-3xl font-bold lg:text-4xl">
            Welcome, {user?.first_name}!
          </h2>

          <p className="mt-3 max-w-2xl text-sm leading-7 text-slate-400">
            Find founders aligned with your background,
            create meaningful introductions, and manage
            your professional connections in one place.
          </p>

          <div className="mt-6 flex flex-wrap gap-3">
            <Link
              to="/discover"
              className="btn-primary"
            >
              <Compass size={18} />
              Discover founders
              <ArrowRight size={16} />
            </Link>

            <Link
              to="/profile"
              className="rounded-xl border border-white/20 px-5 py-3 text-sm font-semibold hover:bg-white/10"
            >
              Improve my profile
            </Link>
          </div>
        </div>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map((stat) => (
          <Link
            key={stat.label}
            to={stat.link}
            className="surface-card hover:border-indigo-300 hover:shadow-md"
          >
            <div className="flex items-center justify-between">
              <div className={`rounded-xl p-3 ${stat.color}`}>
                <stat.icon size={23} />
              </div>

              <ArrowRight
                size={17}
                className="text-slate-400"
              />
            </div>

            <p className="mt-5 text-3xl font-bold">
              {stat.value}
            </p>

            <p className="mt-1 text-sm text-slate-500">
              {stat.label}
            </p>
          </Link>
        ))}
      </section>

      <section className="grid gap-5 xl:grid-cols-3">
        <div className="surface-card">
          <div className="flex items-center gap-3">
            <UserRound
              size={21}
              className="text-indigo-600"
            />

            <h3 className="font-semibold">
              Profile strength
            </h3>
          </div>

          <p className="mt-6 text-4xl font-bold">
            {data.profile.completion_percentage}%
          </p>

          <div className="mt-4 h-2.5 overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800">
            <div
              className="h-full rounded-full bg-indigo-600"
              style={{
                width: `${data.profile.completion_percentage}%`,
              }}
            />
          </div>

          <p className="mt-4 text-sm leading-6 text-slate-500">
            {data.profile.ready_for_matching
              ? "Your profile is ready for founder matching."
              : "Add your skills, experience and interests to unlock relevant recommendations."}
          </p>

          <Link
            to="/profile"
            className="mt-5 inline-flex items-center gap-2 text-sm font-semibold text-indigo-600 dark:text-indigo-400"
          >
            Complete your profile
            <ArrowRight size={16} />
          </Link>
        </div>

        <div className="surface-card xl:col-span-2">
          <div className="mb-5 flex items-center justify-between">
            <div>
              <h3 className="font-semibold">
                Outreach pipeline
              </h3>

              <p className="mt-1 text-xs text-slate-500">
                Manually recorded professional interactions
              </p>
            </div>

            <Link
              to="/pipeline"
              className="text-sm font-semibold text-indigo-600 dark:text-indigo-400"
            >
              View pipeline
            </Link>
          </div>

          <div className="h-56 w-full">
            <ResponsiveContainer
              width="100%"
              height="100%"
            >
              <BarChart data={chartData}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="#94a3b8"
                  strokeOpacity={0.2}
                />

                <XAxis
                  dataKey="name"
                  tick={{ fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                />

                <YAxis
                  allowDecimals={false}
                  tick={{ fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                />

                <Tooltip />

                <Bar
                  dataKey="count"
                  name="Founders"
                  fill="#6366f1"
                  radius={[6, 6, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      <section className="grid gap-5 xl:grid-cols-3">
        <div className="surface-card xl:col-span-2">
          <div className="flex items-center gap-3">
            <Activity
              size={21}
              className="text-indigo-600"
            />

            <h3 className="font-semibold">
              Outreach activity
            </h3>
          </div>

          <p className="mt-2 text-sm text-slate-500">
            Test and simulated outreach events over the last 84 days.
          </p>

          <div className="mt-6 grid grid-flow-col grid-rows-7 gap-1.5 overflow-x-auto">
            {activityDays.map((day) => (
              <div
                key={day.date}
                title={`${day.date}: ${day.count} events`}
                className={`aspect-square min-w-3 rounded-sm ${
                  day.count === 0
                    ? "bg-slate-100 dark:bg-slate-800"
                    : day.count === 1
                      ? "bg-indigo-300"
                      : day.count <= 3
                        ? "bg-indigo-500"
                        : "bg-indigo-700"
                }`}
              />
            ))}
          </div>

          <div className="mt-5 flex justify-end gap-2 text-xs text-slate-500">
            Less
            <span className="h-3 w-3 rounded-sm bg-slate-100 dark:bg-slate-800" />
            <span className="h-3 w-3 rounded-sm bg-indigo-300" />
            <span className="h-3 w-3 rounded-sm bg-indigo-500" />
            <span className="h-3 w-3 rounded-sm bg-indigo-700" />
            More
          </div>
        </div>

        <div className="surface-card">
          <div className="flex items-center gap-3">
            <ShieldCheck
              size={22}
              className="text-emerald-600"
            />

            <h3 className="font-semibold">
              Outreach safety
            </h3>
          </div>

          <div className="mt-6 space-y-4 text-sm">
            {[
              [
                "Simulated deliveries",
                data.summary.simulated_deliveries,
              ],
              [
                "Test emails sent",
                data.summary.test_emails_sent,
              ],
              [
                "Actual founder emails sent",
                data.summary.founder_emails_sent_by_app,
              ],
              [
                "Source-backed email coverage",
                `${data.emailCoverage}%`,
              ],
            ].map(([label, value]) => (
              <div
                key={label}
                className="flex items-center justify-between gap-3 border-b border-slate-100 pb-3 dark:border-slate-800"
              >
                <span className="text-slate-500">
                  {label}
                </span>

                <span className="font-semibold">
                  {value}
                </span>
              </div>
            ))}
          </div>

          <p className="mt-4 text-xs leading-5 text-emerald-600">
            Actual founder delivery is disabled.
            Unverified contact details are never guessed.
          </p>
        </div>
      </section>
    </div>
  );
}