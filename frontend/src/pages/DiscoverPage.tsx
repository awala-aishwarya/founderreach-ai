import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import {
  Search,
  Sparkles,
  MapPin,
  Building2,
  ArrowRight,
  RefreshCw,
  ShieldCheck,
  SlidersHorizontal,
  Users,
} from "lucide-react";

import api, { getErrorMessage } from "../services/api";

import Loading from "../components/ui/Loading";
import EmptyState from "../components/ui/EmptyState";

interface FounderMatch {
  founder_id: number;
  founder_name: string;
  founder_role?: string;
  role?: string;
  startup_name: string;
  industry?: string;
  startup_industry?: string;
  city?: string;
  startup_city?: string;
  score?: number;
  match_score?: number;
  rank: number;
  evidence_coverage: number;
  shared_skills: string[];
  aligned_interests: string[];
  reasons?: string[];
  match_reasons?: string[];
  email_status: string;
  email_confidence: number;
}

interface Filters {
  industries: string[];
  cities: string[];
}

function scoreOf(item: FounderMatch) {
  return item.match_score ?? item.score ?? 0;
}

function industryOf(item: FounderMatch) {
  return item.startup_industry || item.industry || "";
}

function cityOf(item: FounderMatch) {
  return item.startup_city || item.city || "";
}

export default function DiscoverPage() {
  const [matches, setMatches] = useState<FounderMatch[]>([]);
  const [filters, setFilters] = useState<Filters>({
    industries: [],
    cities: [],
  });

  const [search, setSearch] = useState("");
  const [industry, setIndustry] = useState("");
  const [city, setCity] = useState("");
  const [minimumScore, setMinimumScore] = useState(0);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadMatches() {
    setLoading(true);
    setError("");

    try {
      const [recommendations, availableFilters] =
        await Promise.all([
          api.get("/matching/recommendations", {
            params: { limit: 100 },
          }),
          api.get("/startups/filters"),
        ]);

      setMatches(recommendations.data.matches || []);
      setFilters(availableFilters.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadMatches();
  }, []);

  const filteredMatches = useMemo(() => {
    const query = search.trim().toLowerCase();

    return matches.filter((item) => {
      const text = [
        item.founder_name,
        item.startup_name,
        item.founder_role,
        item.role,
        industryOf(item),
        cityOf(item),
        ...(item.shared_skills || []),
        ...(item.aligned_interests || []),
      ].join(" ").toLowerCase();

      return (
        (!query || text.includes(query)) &&
        (!industry || industryOf(item) === industry) &&
        (!city || cityOf(item) === city) &&
        scoreOf(item) >= minimumScore
      );
    });
  }, [matches, search, industry, city, minimumScore]);

  function resetFilters() {
    setSearch("");
    setIndustry("");
    setCity("");
    setMinimumScore(0);
  }

  return (
    <div className="space-y-6">
      <section className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="mb-2 flex items-center gap-2 text-sm font-medium text-indigo-600 dark:text-indigo-400">
            <Sparkles size={18} />
            AI-powered recommendations
          </div>

          <h2 className="text-3xl font-bold">
            Discover your next connection
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Explore Indian startup founders ranked by
            relevance to your professional profile.
          </p>
        </div>

        <button
          onClick={loadMatches}
          disabled={loading}
          className="btn-secondary"
        >
          <RefreshCw
            size={17}
            className={loading ? "animate-spin" : ""}
          />
          Refresh matches
        </button>
      </section>

      <div className="grid gap-4 md:grid-cols-3">
        <div className="surface-card">
          <Users size={22} className="text-indigo-600" />

          <p className="mt-3 text-3xl font-bold">
            {matches.length}
          </p>

          <p className="mt-1 text-sm text-slate-500">
            Recommended founders
          </p>
        </div>

        <div className="surface-card">
          <Building2 size={22} className="text-violet-600" />

          <p className="mt-3 text-3xl font-bold">
            {new Set(matches.map((item) => item.startup_name)).size}
          </p>

          <p className="mt-1 text-sm text-slate-500">
            Matching startups
          </p>
        </div>

        <div className="surface-card">
          <Sparkles size={22} className="text-emerald-600" />

          <p className="mt-3 text-3xl font-bold">
            {matches.length
              ? Math.max(...matches.map(scoreOf)).toFixed(1)
              : "0"}%
          </p>

          <p className="mt-1 text-sm text-slate-500">
            Highest relevance score
          </p>
        </div>
      </div>

      <section className="surface-card">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="flex items-center gap-2 font-semibold">
            <SlidersHorizontal size={19} />
            Filter recommendations
          </h3>

          <button
            onClick={resetFilters}
            className="text-sm font-medium text-indigo-600"
          >
            Reset filters
          </button>
        </div>

        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="relative">
            <Search
              size={18}
              className="absolute left-3 top-3.5 text-slate-400"
            />

            <input
              className="input-field pl-10"
              placeholder="Search founder or startup..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </div>

          <select
            className="input-field"
            value={industry}
            onChange={(event) => setIndustry(event.target.value)}
          >
            <option value="">All industries</option>

            {filters.industries.map((item) => (
              <option key={item}>{item}</option>
            ))}
          </select>

          <select
            className="input-field"
            value={city}
            onChange={(event) => setCity(event.target.value)}
          >
            <option value="">All locations</option>

            {filters.cities.map((item) => (
              <option key={item}>{item}</option>
            ))}
          </select>

          <select
            className="input-field"
            value={minimumScore}
            onChange={(event) =>
              setMinimumScore(Number(event.target.value))
            }
          >
            <option value={0}>Any match score</option>
            <option value={20}>20% and above</option>
            <option value={30}>30% and above</option>
            <option value={40}>40% and above</option>
            <option value={50}>50% and above</option>
            <option value={70}>70% and above</option>
          </select>
        </div>
      </section>

      <div className="rounded-xl border border-indigo-100 bg-indigo-50 p-4 text-sm leading-6 text-indigo-800 dark:border-indigo-900 dark:bg-indigo-500/10 dark:text-indigo-300">
        <strong>How matching works:</strong> Recommendations
        combine semantic similarity, technical skills,
        industry interests, available founder background
        and location preferences. Scores indicate relevance,
        not hiring probability.
      </div>

      {loading ? (
        <Loading message="Finding relevant founders using AI..." />
      ) : error ? (
        <div className="surface-card">
          <EmptyState
            title="Unable to load recommendations"
            description={error}
            action={
              <div className="flex gap-3">
                <Link to="/profile" className="btn-primary">
                  Improve profile
                </Link>

                <button
                  onClick={loadMatches}
                  className="btn-secondary"
                >
                  Retry
                </button>
              </div>
            }
          />
        </div>
      ) : filteredMatches.length === 0 ? (
        <div className="surface-card">
          <EmptyState
            title="No matching founders"
            description="Try adjusting your filters or updating your profile."
            action={
              <button
                onClick={resetFilters}
                className="btn-primary"
              >
                Reset filters
              </button>
            }
          />
        </div>
      ) : (
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold">
              Ranked recommendations
            </h3>

            <span className="text-sm text-slate-500">
              {filteredMatches.length} results
            </span>
          </div>

          {filteredMatches.map((item) => (
            <article
              key={item.founder_id}
              className="surface-card hover:border-indigo-300"
            >
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div className="flex items-start gap-4">
                  <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-indigo-100 text-lg font-bold text-indigo-600 dark:bg-indigo-500/15 dark:text-indigo-300">
                    {item.founder_name
                      .split(" ")
                      .slice(0, 2)
                      .map((name) => name.charAt(0))
                      .join("")}
                  </div>

                  <div>
                    <div className="text-xs text-slate-400">
                      Rank #{item.rank}
                    </div>

                    <h3 className="mt-1 text-lg font-bold">
                      {item.founder_name}
                    </h3>

                    <p className="text-sm text-slate-500">
                      {item.founder_role || item.role || "Founder"}
                      {" · "}
                      {item.startup_name}
                    </p>

                    <div className="mt-2 flex flex-wrap gap-4 text-xs text-slate-500">
                      <span className="flex items-center gap-1.5">
                        <MapPin size={14} />
                        {cityOf(item) || "India"}
                      </span>

                      <span className="flex items-center gap-1.5">
                        <Building2 size={14} />
                        {industryOf(item)}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="min-w-32 rounded-xl bg-indigo-50 p-3 text-center dark:bg-indigo-500/10">
                  <p className="text-2xl font-bold text-indigo-600 dark:text-indigo-300">
                    {scoreOf(item).toFixed(1)}%
                  </p>

                  <p className="text-xs text-slate-500">
                    Relevance score
                  </p>
                </div>
              </div>

              <div className="mt-5 rounded-xl bg-slate-50 p-4 dark:bg-slate-800/60">
                <h4 className="mb-3 flex items-center gap-2 text-sm font-semibold">
                  <Sparkles size={16} className="text-indigo-600" />
                  Why this founder matches
                </h4>

                <div className="space-y-2">
                  {(item.reasons || item.match_reasons || [])
                    .slice(0, 3)
                    .map((reason) => (
                      <p
                        key={reason}
                        className="text-sm leading-6 text-slate-600 dark:text-slate-300"
                      >
                        • {reason}
                      </p>
                    ))}
                </div>

                <div className="mt-3 flex flex-wrap gap-2">
                  {Array.from(new Set([
                    ...(item.shared_skills || []),
                    ...(item.aligned_interests || []),
                  ])).map((tag) => (
                    <span
                      key={tag}
                      className="rounded-full bg-indigo-100 px-3 py-1 text-xs font-medium text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-300"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </div>

              <div className="mt-5 flex flex-wrap items-center justify-between gap-4">
                <div className="flex flex-wrap gap-4 text-xs text-slate-500">
                  <span className="flex items-center gap-1.5">
                    <ShieldCheck size={15} />
                    Email: {item.email_status.replaceAll("_", " ")}
                  </span>

                  <span>
                    Evidence coverage: {item.evidence_coverage}%
                  </span>
                </div>

                <Link
                  to={`/founders/${item.founder_id}`}
                  className="btn-primary"
                >
                  View founder dossier
                  <ArrowRight size={17} />
                </Link>
              </div>
            </article>
          ))}
        </section>
      )}
    </div>
  );
}