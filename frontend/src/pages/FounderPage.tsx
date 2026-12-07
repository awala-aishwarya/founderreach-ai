import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import {
  ArrowLeft,
  Building2,
  MapPin,
  Globe2,
  ExternalLink,
  Sparkles,
  GraduationCap,
  BriefcaseBusiness,
  Mail,
  ShieldCheck,
  AlertCircle,
  Loader2,
  FileText,
} from "lucide-react";

import toast from "react-hot-toast";

import api, { getErrorMessage } from "../services/api";
import Loading from "../components/ui/Loading";
import EmptyState from "../components/ui/EmptyState";

interface Startup {
  id: number;
  name: string;
  website: string;
  description: string;
  industry: string;
  city: string;
  country: string;
  founded_year: number | null;
  funding_stage: string;
  company_size: string;
  technologies: string[];
  tags: string[];
  careers_url: string;
  source_urls: string[];
}

type BackgroundEntry = string | Record<string, unknown>;

interface Founder {
  id: number;
  full_name: string;
  role: string;
  location: string;
  bio: string;
  education: BackgroundEntry[];
  experience: BackgroundEntry[];
  skills: string[];
  interests: string[];
  linkedin_url: string;
  professional_url: string;
  email: string | null;
  email_status: string;
  email_confidence: number;
  source_urls: string[];
  startup: Startup;
}

interface Match {
  score?: number;
  match_score?: number;
  evidence_coverage: number;
  breakdown?: Record<string, number | null>;
  score_breakdown?: Record<string, number | null>;
  reasons?: string[];
  match_reasons?: string[];
  shared_skills: string[];
  aligned_interests: string[];
  background_matches: string[];
}

interface Verification {
  email: string | null;
  email_status: string;
  email_confidence: number;
  email_source: string;
  email_checked_at: string | null;
  mailbox_verified: boolean;
  limitations: string[];
}

function entryText(entry: BackgroundEntry) {
  return typeof entry === "string"
    ? entry
    : Object.values(entry)
        .filter((value) => value !== null && value !== "")
        .join(" · ");
}

function safeUrl(value: string) {
  try {
    const url = new URL(value);
    return ["https:", "http:"].includes(url.protocol)
      ? url.href
      : null;
  } catch {
    return null;
  }
}

function ExternalSource({
  url,
  label,
}: {
  url: string;
  label?: string;
}) {
  const href = safeUrl(url);

  if (!href) return null;

  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="inline-flex items-center gap-2 break-all text-sm font-medium text-indigo-600 hover:underline dark:text-indigo-400"
    >
      {label || url}
      <ExternalLink size={14} className="shrink-0" />
    </a>
  );
}

export default function FounderPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [founder, setFounder] = useState<Founder | null>(null);
  const [match, setMatch] = useState<Match | null>(null);
  const [verification, setVerification] =
    useState<Verification | null>(null);

  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");
  const [tone, setTone] = useState("professional");

  async function loadFounder() {
    setLoading(true);
    setError("");
    setFounder(null);
    setMatch(null);
    setVerification(null);

    try {
      const [details, emailDetails] = await Promise.all([
        api.get(`/founders/${id}`),
        api.get(`/email-verification/founders/${id}`),
      ]);

      setFounder(details.data);
      setVerification(emailDetails.data);

      try {
        const result = await api.get(`/matching/founders/${id}`);
        setMatch(result.data);
      } catch {
        setMatch(null);
      }
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadFounder();
  }, [id]);

  async function generateDraft() {
    if (!founder) return;

    setGenerating(true);

    try {
      const { data } = await api.post(
        "/outreach/drafts/generate",
        {
          founder_id: founder.id,
          draft_type: "outreach",
          tone,
        }
      );

      toast.success("Personalized email draft created.");

      navigate(`/messages?draft=${data.id}`);
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setGenerating(false);
    }
  }

  if (loading) {
    return <Loading message="Preparing founder dossier..." />;
  }

  if (error || !founder) {
    return (
      <div className="surface-card">
        <EmptyState
          title="Founder details unavailable"
          description={error || "Founder not found."}
          action={
            <Link to="/discover" className="btn-primary">
              Back to discovery
            </Link>
          }
        />
      </div>
    );
  }

  const startup = founder.startup;
  const score = match?.match_score ?? match?.score ?? 0;

  const sources = Array.from(
    new Set([
      ...(founder.source_urls || []),
      ...(startup.source_urls || []),
    ])
  );

  const breakdown =
    match?.score_breakdown || match?.breakdown || {};

  return (
    <div className="space-y-6">
      <Link
        to="/discover"
        className="inline-flex items-center gap-2 text-sm font-medium text-slate-500 hover:text-indigo-600"
      >
        <ArrowLeft size={17} />
        Back to recommendations
      </Link>

      <section className="relative overflow-hidden rounded-3xl bg-slate-950 p-8 text-white">
        <div className="absolute right-0 top-0 h-64 w-64 rounded-full bg-indigo-600/25 blur-[90px]" />

        <div className="relative flex flex-wrap items-center justify-between gap-6">
          <div className="flex flex-wrap items-center gap-5">
            <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-indigo-500/20 text-3xl font-bold text-indigo-300">
              {founder.full_name
                .split(" ")
                .slice(0, 2)
                .map((name) => name.charAt(0))
                .join("")}
            </div>

            <div>
              <p className="mb-2 text-xs uppercase tracking-widest text-indigo-300">
                Founder dossier
              </p>

              <h2 className="text-3xl font-bold">
                {founder.full_name}
              </h2>

              <p className="mt-2 text-slate-300">
                {founder.role} at {startup.name}
              </p>

              <div className="mt-3 flex items-center gap-2 text-sm text-slate-400">
                <MapPin size={16} />
                {founder.location || startup.city || "India"}
              </div>
            </div>
          </div>

          {match && (
            <div className="rounded-2xl border border-indigo-400/20 bg-indigo-500/10 px-7 py-5 text-center">
              <p className="text-4xl font-bold text-indigo-300">
                {score.toFixed(1)}%
              </p>

              <p className="mt-2 text-xs text-slate-400">
                Profile relevance
              </p>
            </div>
          )}
        </div>
      </section>

      <div className="grid gap-6 xl:grid-cols-3">
        <div className="space-y-6 xl:col-span-2">
          <section className="surface-card">
            <h3 className="text-lg font-semibold">
              About the founder
            </h3>

            <p className="mt-4 text-sm leading-7 text-slate-600 dark:text-slate-300">
              {founder.bio || "Additional biography is not available."}
            </p>

            <div className="mt-5 flex flex-wrap gap-4">
              {founder.linkedin_url && (
                <ExternalSource
                  url={founder.linkedin_url}
                  label="LinkedIn profile"
                />
              )}

              {founder.professional_url && (
                <ExternalSource
                  url={founder.professional_url}
                  label="Professional website"
                />
              )}
            </div>
          </section>

          <section className="surface-card">
            <h3 className="flex items-center gap-2 text-lg font-semibold">
              <Building2 size={21} className="text-indigo-600" />
              About {startup.name}
            </h3>

            <p className="mt-4 text-sm leading-7 text-slate-600 dark:text-slate-300">
              {startup.description}
            </p>

            <div className="mt-5 grid gap-4 sm:grid-cols-2">
              {[
                ["Industry", startup.industry],
                ["Location", `${startup.city}, ${startup.country}`],
                ["Founded", startup.founded_year || "Unknown"],
                ["Funding stage", startup.funding_stage],
                ["Company size", startup.company_size],
              ].map(([label, value]) => (
                <div
                  key={label}
                  className="rounded-xl bg-slate-50 p-4 dark:bg-slate-800"
                >
                  <p className="text-xs text-slate-500">
                    {label}
                  </p>

                  <p className="mt-1 text-sm font-semibold">
                    {value || "Unknown"}
                  </p>
                </div>
              ))}
            </div>

            <h4 className="mt-6 text-sm font-semibold">
              Technology and product focus
            </h4>

            <div className="mt-3 flex flex-wrap gap-2">
              {startup.technologies.map((technology) => (
                <span
                  key={technology}
                  className="rounded-full bg-indigo-100 px-3 py-1.5 text-xs text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-300"
                >
                  {technology}
                </span>
              ))}
            </div>

            <p className="mt-3 text-xs text-slate-500">
              These categories describe available company information,
              not necessarily a confirmed internal technology stack.
            </p>

            <div className="mt-5 flex flex-wrap gap-4">
              <span className="flex items-center gap-2">
                <Globe2 size={17} />
                <ExternalSource
                  url={startup.website}
                  label="Company website"
                />
              </span>

              {startup.careers_url && (
                <ExternalSource
                  url={startup.careers_url}
                  label="Careers page"
                />
              )}
            </div>
          </section>

          <section className="surface-card">
            <h3 className="flex items-center gap-2 text-lg font-semibold">
              <GraduationCap size={22} className="text-indigo-600" />
              Education
            </h3>

            {founder.education.length ? (
              <div className="mt-4 space-y-3">
                {founder.education.map((entry, index) => (
                  <p
                    key={index}
                    className="rounded-xl bg-slate-50 p-4 text-sm dark:bg-slate-800"
                  >
                    {entryText(entry)}
                  </p>
                ))}
              </div>
            ) : (
              <p className="mt-4 text-sm text-slate-500">
                Education information is not available in the dataset.
              </p>
            )}
          </section>

          <section className="surface-card">
            <h3 className="flex items-center gap-2 text-lg font-semibold">
              <BriefcaseBusiness size={22} className="text-indigo-600" />
              Professional experience
            </h3>

            {founder.experience.length ? (
              <div className="mt-4 space-y-3">
                {founder.experience.map((entry, index) => (
                  <p
                    key={index}
                    className="rounded-xl bg-slate-50 p-4 text-sm dark:bg-slate-800"
                  >
                    {entryText(entry)}
                  </p>
                ))}
              </div>
            ) : (
              <p className="mt-4 text-sm text-slate-500">
                Additional professional history is not available.
              </p>
            )}
          </section>

          <section className="surface-card">
            <h3 className="flex items-center gap-2 text-lg font-semibold">
              <FileText size={21} className="text-indigo-600" />
              Data sources
            </h3>

            <p className="mt-2 text-sm text-slate-500">
              Review the original sources behind this dossier.
            </p>

            <div className="mt-4 space-y-4">
              {sources.map((source) => (
                <div key={source}>
                  <ExternalSource url={source} />
                </div>
              ))}
            </div>
          </section>
        </div>

        <div className="space-y-6">
          <section className="surface-card">
            <h3 className="flex items-center gap-2 font-semibold">
              <Sparkles size={21} className="text-indigo-600" />
              Why you match
            </h3>

            {match ? (
              <>
                <div className="mt-5 space-y-3">
                  {(match.reasons || match.match_reasons || [])
                    .map((reason) => (
                      <p
                        key={reason}
                        className="rounded-lg bg-indigo-50 p-3 text-sm leading-6 text-indigo-800 dark:bg-indigo-500/10 dark:text-indigo-300"
                      >
                        {reason}
                      </p>
                    ))}
                </div>

                <h4 className="mt-6 text-sm font-semibold">
                  Score breakdown
                </h4>

                <div className="mt-4 space-y-4">
                  {Object.entries(breakdown).map(([key, value]) => (
                    <div key={key}>
                      <div className="mb-2 flex justify-between gap-2 text-xs">
                        <span className="capitalize text-slate-500">
                          {key.replaceAll("_", " ")}
                        </span>

                        <span className="font-semibold">
                          {value === null
                            ? "Unavailable"
                            : `${value.toFixed(1)}%`}
                        </span>
                      </div>

                      <div className="h-2 overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800">
                        <div
                          className="h-full rounded-full bg-indigo-600"
                          style={{
                            width: `${Math.max(0, Math.min(100, value ?? 0))}%`,
                          }}
                        />
                      </div>
                    </div>
                  ))}
                </div>

                <p className="mt-5 text-xs text-slate-500">
                  Evidence coverage: {match.evidence_coverage}%
                </p>

                <p className="mt-2 text-xs leading-5 text-slate-500">
                  Relevance is estimated using available information.
                  Missing evidence is not treated as a confirmed mismatch.
                </p>
              </>
            ) : (
              <p className="mt-4 text-sm text-slate-500">
                Match information is currently unavailable.
                Complete your profile or retry discovery.
              </p>
            )}
          </section>

          <section className="surface-card">
            <h3 className="flex items-center gap-2 font-semibold">
              <ShieldCheck size={21} className="text-emerald-600" />
              Email verification
            </h3>

            <div className="mt-5 rounded-xl bg-slate-50 p-4 dark:bg-slate-800">
              <p className="text-xs text-slate-500">
                Professional email
              </p>

              <p className="mt-2 break-all text-sm font-semibold">
                {verification?.email || "Not available"}
              </p>

              <p className="mt-3 text-xs capitalize text-slate-500">
                Status: {verification?.email_status.replaceAll("_", " ") || "Unknown"}
              </p>

              <p className="mt-2 text-xs text-slate-500">
                Confidence: {Math.round((verification?.email_confidence || 0) * 100)}%
              </p>

              <p className="mt-2 text-xs text-slate-500">
                Mailbox verified: {verification?.mailbox_verified ? "Yes" : "No"}
              </p>
            </div>

            {verification?.email_source && (
              <div className="mt-4">
                <ExternalSource
                  url={verification.email_source}
                  label="Contact evidence"
                />
              </div>
            )}

            <div className="mt-4 flex items-start gap-2 text-xs leading-5 text-amber-600">
              <AlertCircle size={17} className="shrink-0" />

              <span>
                Missing addresses are never guessed.
                DNS validation alone cannot establish
                individual mailbox ownership.
              </span>
            </div>
          </section>

          <section className="surface-card">
            <h3 className="flex items-center gap-2 font-semibold">
              <Mail size={21} className="text-indigo-600" />
              Personalized outreach
            </h3>

            <p className="mt-3 text-sm leading-6 text-slate-500">
              Create an introduction using your profile
              and available founder and startup information.
            </p>

            <label
              htmlFor="tone"
              className="field-label mt-5"
            >
              Email tone
            </label>

            <select
              id="tone"
              className="input-field"
              value={tone}
              onChange={(event) => setTone(event.target.value)}
            >
              <option value="professional">Professional</option>
              <option value="friendly">Friendly</option>
              <option value="concise">Concise</option>
            </select>

            <button
              onClick={generateDraft}
              disabled={generating}
              className="btn-primary mt-4 w-full"
            >
              {generating ? (
                <Loader2 size={18} className="animate-spin" />
              ) : (
                <Sparkles size={18} />
              )}

              Generate personalized email
            </button>

            <p className="mt-4 text-xs leading-5 text-slate-500">
              Draft creation does not send an email.
              Review and approval are required.
              Founder delivery is disabled.
            </p>
          </section>
        </div>
      </div>
    </div>
  );
}