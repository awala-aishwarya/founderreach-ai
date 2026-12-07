import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { Link } from "react-router-dom";

import {
  UserRound,
  UploadCloud,
  FileText,
  GraduationCap,
  BriefcaseBusiness,
  Code2,
  Target,
  Save,
  Trash2,
  Loader2,
  Sparkles,
  ArrowRight,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";

import toast from "react-hot-toast";

import api, { getErrorMessage } from "../services/api";
import { useAuth } from "../context/AuthContext";

import Loading from "../components/ui/Loading";

import type {
  CandidateProfile,
  ProfileStatus,
} from "../types";

const emptyForm = {
  full_name: "",
  headline: "",
  location: "",
  summary: "",
  education: "",
  experience: "",
  projects: "",
  skills: "",
  interests: "",
  target_roles: "",
  preferred_locations: "",
  preferred_industries: "",
  work_mode: "flexible",
  github_url: "",
  linkedin_url: "",
  portfolio_url: "",
};

type ProfileForm = typeof emptyForm;

function listToText(value: unknown): string {
  if (!Array.isArray(value)) return "";

  return value
    .map((item) =>
      typeof item === "string"
        ? item
        : item?.description || ""
    )
    .filter(Boolean)
    .join("\n");
}

function profileToForm(
  profile: Partial<CandidateProfile>
): ProfileForm {
  return {
    full_name: profile.full_name || "",
    headline: profile.headline || "",
    location: profile.location || "",
    summary: profile.summary || "",
    education: listToText(profile.education),
    experience: listToText(profile.experience),
    projects: listToText(profile.projects),
    skills: profile.skills?.join(", ") || "",
    interests: profile.interests?.join(", ") || "",
    target_roles: profile.target_roles?.join(", ") || "",
    preferred_locations:
      profile.preferred_locations?.join(", ") || "",
    preferred_industries:
      profile.preferred_industries?.join(", ") || "",
    work_mode: profile.work_mode || "flexible",
    github_url: profile.github_url || "",
    linkedin_url: profile.linkedin_url || "",
    portfolio_url: profile.portfolio_url || "",
  };
}

function splitValues(value: string): string[] {
  return Array.from(
    new Set(
      value
        .split(/[,\n]/)
        .map((item) => item.trim())
        .filter(Boolean)
    )
  );
}

function splitEntries(value: string) {
  return value
    .split("\n")
    .map((description) => description.trim())
    .filter(Boolean)
    .map((description) => ({ description }));
}

export default function ProfilePage() {
  const { user } = useAuth();

  const fileInput = useRef<HTMLInputElement>(null);

  const [form, setForm] =
    useState<ProfileForm>(emptyForm);

  const [status, setStatus] =
    useState<ProfileStatus | null>(null);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [warnings, setWarnings] = useState<string[]>([]);
  const [needsReview, setNeedsReview] = useState(false);
  const [filename, setFilename] = useState("");

  async function loadProfile() {
    setLoading(true);
    setError("");

    try {
      const [profileResponse, statusResponse] =
        await Promise.all([
          api.get("/profile"),
          api.get("/profile/status"),
        ]);

      setForm(profileToForm(profileResponse.data));
      setStatus(statusResponse.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadProfile();
  }, []);

  function updateField(
    key: keyof ProfileForm,
    value: string
  ) {
    setForm((previous) => ({
      ...previous,
      [key]: value,
    }));
  }

  async function uploadResume(file: File) {
    if (user?.is_demo) {
      toast.error("Create an account to upload a resume.");
      return;
    }

    if (!/\.(pdf|docx|txt)$/i.test(file.name)) {
      toast.error("Choose a PDF, DOCX or TXT file.");
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      toast.error("Maximum file size is 5 MB.");
      return;
    }

    setUploading(true);
    setWarnings([]);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const { data } = await api.post(
        "/profile/resume",
        formData
      );

      const extracted = profileToForm(
        data.extracted_profile
      );

      setForm((previous) => {
        const merged = { ...previous };

        const fields = [
          "full_name",
          "location",
          "summary",
          "education",
          "experience",
          "projects",
          "skills",
          "interests",
          "github_url",
          "linkedin_url",
          "portfolio_url",
        ] as const;

        fields.forEach((field) => {
          if (extracted[field]) {
            merged[field] = extracted[field];
          }
        });

        return merged;
      });

      setFilename(data.filename);
      setWarnings(data.warnings || []);
      setNeedsReview(true);

      const result = await api.get("/profile/status");
      setStatus(result.data);

      toast.success("Resume parsed. Review the extracted information.");
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setUploading(false);

      if (fileInput.current) {
        fileInput.current.value = "";
      }
    }
  }

  async function removeResume() {
    if (!window.confirm(
      "Remove your uploaded resume? Saved profile information will be retained."
    )) return;

    try {
      await api.delete("/profile/resume");

      const result = await api.get("/profile/status");

      setStatus(result.data);
      setFilename("");

      toast.success("Uploaded resume removed.");
    } catch (err) {
      toast.error(getErrorMessage(err));
    }
  }

  async function saveProfile(event: FormEvent) {
    event.preventDefault();
    setSaving(true);

    try {
      const payload = {
        ...form,
        education: splitEntries(form.education),
        experience: splitEntries(form.experience),
        projects: splitEntries(form.projects),
        skills: splitValues(form.skills),
        interests: splitValues(form.interests),
        target_roles: splitValues(form.target_roles),
        preferred_locations: splitValues(
          form.preferred_locations
        ),
        preferred_industries: splitValues(
          form.preferred_industries
        ),
      };

      const { data } = await api.patch(
        "/profile",
        payload
      );

      setForm(profileToForm(data));

      const result = await api.get("/profile/status");

      setStatus(result.data);
      setNeedsReview(false);
      setWarnings([]);

      toast.success("Profile saved successfully.");
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  function field(
    key: keyof ProfileForm,
    label: string,
    placeholder = "",
    multiline = false
  ) {
    return (
      <div>
        <label htmlFor={key} className="field-label">
          {label}
        </label>

        {multiline ? (
          <textarea
            id={key}
            rows={4}
            className="input-field resize-y"
            placeholder={placeholder}
            value={form[key]}
            onChange={(event) =>
              updateField(key, event.target.value)
            }
          />
        ) : (
          <input
            id={key}
            className="input-field"
            placeholder={placeholder}
            value={form[key]}
            onChange={(event) =>
              updateField(key, event.target.value)
            }
          />
        )}
      </div>
    );
  }

  if (loading) {
    return <Loading message="Loading your profile..." />;
  }

  if (error) {
    return (
      <div className="surface-card">
        <p className="text-red-500">{error}</p>

        <button
          onClick={loadProfile}
          className="btn-primary mt-4"
        >
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-3xl font-bold">
            Build your professional profile
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Help FounderReach understand your background
            and career interests.
          </p>
        </div>

        <Link to="/discover" className="btn-secondary">
          Discover founders
          <ArrowRight size={17} />
        </Link>
      </div>

      <div className="grid gap-5 lg:grid-cols-3">
        <section className="surface-card lg:col-span-2">
          <div className="flex items-center gap-3">
            <UploadCloud
              size={24}
              className="text-indigo-600"
            />

            <h3 className="text-lg font-semibold">
              Resume intelligence
            </h3>
          </div>

          <p className="mt-2 text-sm text-slate-500">
            Automatically extract skills, education,
            experience and projects using local NLP.
          </p>

          <input
            ref={fileInput}
            type="file"
            accept=".pdf,.docx,.txt"
            className="hidden"
            onChange={(event) => {
              const file = event.target.files?.[0];
              if (file) void uploadResume(file);
            }}
          />

          <button
            type="button"
            disabled={uploading || user?.is_demo}
            onClick={() => fileInput.current?.click()}
            className="mt-5 flex w-full flex-col items-center rounded-2xl border-2 border-dashed border-indigo-200 bg-indigo-50/50 px-5 py-9 hover:border-indigo-500 dark:border-slate-700 dark:bg-slate-800/40"
          >
            {uploading ? (
              <Loader2
                size={34}
                className="animate-spin text-indigo-600"
              />
            ) : (
              <UploadCloud
                size={34}
                className="text-indigo-600"
              />
            )}

            <span className="mt-3 font-semibold">
              {uploading
                ? "Extracting resume information..."
                : "Click to upload your resume"}
            </span>

            <span className="mt-2 text-xs text-slate-500">
              PDF, DOCX or TXT · Maximum 5 MB
            </span>
          </button>

          {user?.is_demo && (
            <p className="mt-4 text-xs text-indigo-600 dark:text-indigo-400">
              Demo mode includes a sample profile.
              Resume uploads require a registered account.
            </p>
          )}

          {status?.has_resume && (
            <div className="mt-4 flex items-center justify-between rounded-xl bg-emerald-50 p-3 dark:bg-emerald-500/10">
              <div className="flex items-center gap-2 text-sm text-emerald-600">
                <FileText size={18} />
                {filename || "Resume stored"}
              </div>

              <button
                type="button"
                onClick={removeResume}
                aria-label="Remove uploaded resume"
                className="p-2 text-red-500"
              >
                <Trash2 size={17} />
              </button>
            </div>
          )}
        </section>

        <section className="surface-card">
          <h3 className="font-semibold">
            Profile strength
          </h3>

          <p className="mt-5 text-4xl font-bold">
            {status?.completion_percentage || 0}%
          </p>

          <div className="mt-4 h-3 overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800">
            <div
              className="h-full rounded-full bg-indigo-600"
              style={{
                width: `${status?.completion_percentage || 0}%`,
              }}
            />
          </div>

          <div className="mt-5 space-y-3">
            {status?.completed_fields.map((item) => (
              <div
                key={item}
                className="flex items-center gap-2 text-xs capitalize text-slate-500"
              >
                <CheckCircle2
                  size={15}
                  className="text-emerald-500"
                />
                {item.replaceAll("_", " ")}
              </div>
            ))}

            {status?.missing_fields.map((item) => (
              <div
                key={item}
                className="flex items-center gap-2 text-xs capitalize text-slate-500"
              >
                <AlertCircle
                  size={15}
                  className="text-amber-500"
                />
                {item.replaceAll("_", " ")}
              </div>
            ))}
          </div>
        </section>
      </div>

      {needsReview && (
        <div className="rounded-xl border border-amber-200 bg-amber-50 p-5 text-amber-800">
          <div className="flex items-center gap-2 font-semibold">
            <Sparkles size={19} />
            Review extracted information
          </div>

          <p className="mt-2 text-sm">
            Resume extraction is automated and may contain
            errors. Check the populated fields below before
            saving your profile.
          </p>

          {warnings.map((warning) => (
            <p key={warning} className="mt-2 text-xs">
              • {warning}
            </p>
          ))}
        </div>
      )}

      <form onSubmit={saveProfile} className="space-y-5">
        <section className="surface-card">
          <h3 className="mb-5 flex items-center gap-3 font-semibold">
            <UserRound className="text-indigo-600" size={21} />
            Personal information
          </h3>

          <div className="grid gap-5 md:grid-cols-2">
            {field("full_name", "Full name", "Your name")}
            {field("headline", "Professional headline", "AI Engineer")}
            {field("location", "Current location", "Hyderabad, India")}
          </div>

          <div className="mt-5">
            {field("summary", "Professional summary", "Tell us about your background...", true)}
          </div>
        </section>

        <section className="surface-card">
          <h3 className="mb-5 flex items-center gap-3 font-semibold">
            <GraduationCap className="text-indigo-600" size={22} />
            Education and experience
          </h3>

          <div className="grid gap-5 md:grid-cols-2">
            {field(
              "education",
              "Education — one entry per line",
              "B.Tech Computer Science, University, 2026",
              true
            )}

            {field(
              "experience",
              "Work experience — one entry per line",
              "Python Developer Intern at Example Company",
              true
            )}
          </div>
        </section>

        <section className="surface-card">
          <h3 className="mb-5 flex items-center gap-3 font-semibold">
            <Code2 className="text-indigo-600" size={22} />
            Technical background
          </h3>

          <div className="space-y-5">
            {field(
              "skills",
              "Skills — comma separated",
              "Python, React, Machine Learning, SQL",
              true
            )}

            {field(
              "projects",
              "Projects — one entry per line",
              "Built an AI-powered appointment scheduling application",
              true
            )}

            {field(
              "interests",
              "Professional interests — comma separated",
              "AI Agents, Generative AI, Backend Development"
            )}
          </div>
        </section>

        <section className="surface-card">
          <h3 className="mb-5 flex items-center gap-3 font-semibold">
            <Target className="text-indigo-600" size={22} />
            Career preferences
          </h3>

          <div className="grid gap-5 md:grid-cols-2">
            {field(
              "target_roles",
              "Target roles",
              "AI Engineer, Software Engineer"
            )}

            {field(
              "preferred_locations",
              "Preferred locations",
              "Hyderabad, Bengaluru, Remote"
            )}

            {field(
              "preferred_industries",
              "Preferred industries",
              "Artificial Intelligence, Enterprise SaaS"
            )}

            <div>
              <label htmlFor="work_mode" className="field-label">
                Preferred work mode
              </label>

              <select
                id="work_mode"
                className="input-field"
                value={form.work_mode}
                onChange={(event) =>
                  updateField("work_mode", event.target.value)
                }
              >
                <option value="flexible">Flexible</option>
                <option value="remote">Remote</option>
                <option value="onsite">On-site</option>
                <option value="hybrid">Hybrid</option>
              </select>
            </div>
          </div>
        </section>

        <section className="surface-card">
          <h3 className="mb-5 flex items-center gap-3 font-semibold">
            <BriefcaseBusiness className="text-indigo-600" size={22} />
            Professional links
          </h3>

          <div className="grid gap-5 md:grid-cols-2">
            {field("github_url", "GitHub", "https://github.com/...")}
            {field("linkedin_url", "LinkedIn", "https://linkedin.com/in/...")}
            {field("portfolio_url", "Portfolio", "https://...")}
          </div>
        </section>

        <div className="flex flex-wrap justify-end gap-3">
          <button
            type="button"
            onClick={loadProfile}
            disabled={saving || uploading}
            className="btn-secondary"
          >
            Reset unsaved changes
          </button>

          <button
            type="submit"
            disabled={saving || uploading}
            className="btn-primary"
          >
            {saving ? (
              <Loader2 size={18} className="animate-spin" />
            ) : (
              <Save size={18} />
            )}

            Save profile
          </button>
        </div>
      </form>
    </div>
  );
}