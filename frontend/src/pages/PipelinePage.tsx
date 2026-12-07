import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Plus,
  Mail,
  MessageCircle,
  Calendar,
  CheckCircle2,
  Briefcase,
  X,
  Trash2,
  Save,
  Clock,
  ArrowUpRight,
  Users,
} from "lucide-react";
import toast from "react-hot-toast";

import api, { getErrorMessage } from "../services/api";
import Loading from "../components/ui/Loading";
import EmptyState from "../components/ui/EmptyState";

const STAGES = [
  {
    value: "contacted",
    label: "Contacted",
    icon: Mail,
    color: "text-indigo-600",
    border: "border-indigo-500",
    background: "bg-indigo-50 dark:bg-indigo-500/10",
  },
  {
    value: "replied",
    label: "Replied",
    icon: MessageCircle,
    color: "text-sky-600",
    border: "border-sky-500",
    background: "bg-sky-50 dark:bg-sky-500/10",
  },
  {
    value: "meeting_set",
    label: "Meeting set",
    icon: Calendar,
    color: "text-amber-600",
    border: "border-amber-500",
    background: "bg-amber-50 dark:bg-amber-500/10",
  },
  {
    value: "completed",
    label: "Completed",
    icon: CheckCircle2,
    color: "text-emerald-600",
    border: "border-emerald-500",
    background: "bg-emerald-50 dark:bg-emerald-500/10",
  },
  {
    value: "opportunity",
    label: "Opportunity",
    icon: Briefcase,
    color: "text-purple-600",
    border: "border-purple-500",
    background: "bg-purple-50 dark:bg-purple-500/10",
  },
];

interface HistoryEntry {
  from: string | null;
  to: string;
  timestamp: string;
  source: string;
}

interface PipelineRecord {
  id: number;
  founder_id: number;
  founder_name: string;
  founder_role: string;
  startup_name: string;
  startup_industry: string;
  stage: string;
  notes: string;
  next_action: string;
  next_action_due: string | null;
  status_history: HistoryEntry[];
  created_at: string;
  updated_at: string;
}

interface Founder {
  id: number;
  full_name: string;
  role: string;
  startup: {
    name: string;
  };
}

interface FormData {
  founder_id: string;
  stage: string;
  notes: string;
  next_action: string;
  next_action_due: string;
}

const EMPTY_FORM: FormData = {
  founder_id: "",
  stage: "contacted",
  notes: "",
  next_action: "",
  next_action_due: "",
};

function stageLabel(value: string) {
  return (
    STAGES.find((stage) => stage.value === value)?.label ||
    value.replaceAll("_", " ")
  );
}

function formatDate(value: string | null) {
  if (!value) return "No due date";

  const normalized = /Z$|[+-]\d{2}:\d{2}$/.test(value)
    ? value
    : `${value}Z`;

  return new Date(normalized).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function localDateInput(value: string | null) {
  if (!value) return "";

  const normalized = /Z$|[+-]\d{2}:\d{2}$/.test(value)
    ? value
    : `${value}Z`;

  const date = new Date(normalized);

  if (Number.isNaN(date.getTime())) return "";

  const local = new Date(
    date.getTime() - date.getTimezoneOffset() * 60000
  );

  return local.toISOString().slice(0, 16);
}

export default function PipelinePage() {
  const [records, setRecords] = useState<PipelineRecord[]>([]);
  const [founders, setFounders] = useState<Founder[]>([]);
  const [form, setForm] = useState<FormData>({ ...EMPTY_FORM });

  const [editing, setEditing] = useState<PipelineRecord | null>(
    null
  );

  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");

  async function loadPipeline() {
    setLoading(true);
    setError("");

    try {
      const [pipelineResult, founderResult] = await Promise.all([
        api.get("/pipeline"),
        api.get("/founders", {
          params: { page_size: 100 },
        }),
      ]);

      setRecords(pipelineResult.data.items || []);
      setFounders(founderResult.data.items || []);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadPipeline();
  }, []);

  function openCreate() {
    setEditing(null);
    setForm({ ...EMPTY_FORM });
    setShowForm(true);
  }

  function openEdit(record: PipelineRecord) {
    setEditing(record);

    setForm({
      founder_id: String(record.founder_id),
      stage: record.stage,
      notes: record.notes || "",
      next_action: record.next_action || "",
      next_action_due: localDateInput(record.next_action_due),
    });

    setShowForm(true);
  }

  function closeForm() {
    if (busy) return;

    setShowForm(false);
    setEditing(null);
    setForm({ ...EMPTY_FORM });
  }

  function updateField<K extends keyof FormData>(
    key: K,
    value: FormData[K]
  ) {
    setForm((previous) => ({
      ...previous,
      [key]: value,
    }));
  }

  async function saveRecord() {
    if (!editing && !form.founder_id) {
      toast.error("Select a founder first.");
      return;
    }

    setBusy(true);

    try {
      const payload = {
        stage: form.stage,
        notes: form.notes.trim(),
        next_action: form.next_action.trim(),
        next_action_due: form.next_action_due
          ? new Date(form.next_action_due).toISOString()
          : null,
      };

      if (editing) {
        await api.patch(`/pipeline/${editing.id}`, payload);
        toast.success("Connection updated.");
      } else {
        if (!window.confirm(
  "Confirm that this is a manually recorded interaction or a demo test record, not an actual email sent by FounderReach AI."
)) return;

await api.post("/pipeline", {
  ...payload,
  founder_id: Number(form.founder_id),
  confirm_manual_record: true,
});

        toast.success("Founder added to pipeline.");
      }

      setShowForm(false);
      setEditing(null);

      await loadPipeline();
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  async function changeStage(
    record: PipelineRecord,
    stage: string
  ) {
    if (record.stage === stage) return;

    setBusy(true);

    try {
      const { data } = await api.patch(
        `/pipeline/${record.id}`,
        { stage }
      );

      setRecords((previous) =>
        previous.map((item) =>
          item.id === record.id ? data : item
        )
      );

      toast.success(`Moved to ${stageLabel(stage)}.`);
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  async function removeRecord(record: PipelineRecord) {
    if (
      !window.confirm(
        `Remove ${record.founder_name} from your pipeline?`
      )
    ) return;

    setBusy(true);

    try {
      await api.delete(`/pipeline/${record.id}`);

      setRecords((previous) =>
        previous.filter((item) => item.id !== record.id)
      );

      setShowForm(false);
      setEditing(null);

      toast.success("Connection removed.");
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  const availableFounders = founders.filter(
    (founder) =>
      !records.some(
        (record) => record.founder_id === founder.id
      )
  );

  const filteredRecords = records.filter((record) =>
    [
      record.founder_name,
      record.startup_name,
      record.notes,
      record.next_action,
    ]
      .join(" ")
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  if (loading) {
    return <Loading message="Loading outreach pipeline..." />;
  }

  if (error) {
    return (
      <div className="surface-card">
        <EmptyState
          title="Unable to load pipeline"
          description={error}
          action={
            <button
              className="btn-primary"
              onClick={loadPipeline}
            >
              Retry
            </button>
          }
        />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-3xl font-bold">
            Outreach pipeline
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Organize your professional connections,
            conversations and opportunities.
          </p>
        </div>

        <button
          className="btn-primary"
          onClick={openCreate}
          disabled={busy}
        >
          <Plus size={18} />
          Add connection
        </button>
      </div>

      <div className="rounded-xl border border-indigo-200 bg-indigo-50 p-4 text-sm leading-6 text-indigo-800 dark:border-indigo-900 dark:bg-indigo-500/10 dark:text-indigo-300">
        Pipeline stages represent manually recorded
        interactions. Simulated and test emails do not
        count as actual founder contact. Demo records
        are for demonstration purposes.
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          ["Tracked founders", records.length, Users],
          [
            "Replies",
            records.filter((r) => r.stage === "replied").length,
            MessageCircle,
          ],
          [
            "Meetings set",
            records.filter((r) => r.stage === "meeting_set").length,
            Calendar,
          ],
          [
            "Opportunities",
            records.filter((r) => r.stage === "opportunity").length,
            Briefcase,
          ],
        ].map(([label, count, Icon]) => {
          const CardIcon = Icon as typeof Users;

          return (
            <div
              key={String(label)}
              className="surface-card"
            >
              <CardIcon
                size={22}
                className="text-indigo-600"
              />

              <p className="mt-3 text-3xl font-bold">
                {String(count)}
              </p>

              <p className="mt-1 text-sm text-slate-500">
                {String(label)}
              </p>
            </div>
          );
        })}
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <h3 className="text-lg font-semibold">
          Connection board
        </h3>

        <input
          className="input-field max-w-sm"
          placeholder="Search founder or company..."
          value={search}
          onChange={(event) =>
            setSearch(event.target.value)
          }
        />
      </div>

      <div className="overflow-x-auto pb-4">
        <div className="grid min-w-[1100px] grid-cols-5 gap-4">
          {STAGES.map((stage) => {
            const Icon = stage.icon;

            const items = filteredRecords.filter(
              (record) => record.stage === stage.value
            );

            return (
              <section
                key={stage.value}
                className={`min-h-[420px] rounded-xl border border-slate-200 border-t-4 p-3 dark:border-slate-700 ${stage.border} ${stage.background}`}
              >
                <div className="mb-4 flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <Icon
                      size={17}
                      className={stage.color}
                    />

                    <h4 className="text-sm font-semibold">
                      {stage.label}
                    </h4>
                  </div>

                  <span className="rounded-full bg-white px-2 py-1 text-xs font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                    {items.length}
                  </span>
                </div>

                <div className="space-y-3">
                  {items.length === 0 && (
                    <div className="rounded-lg border border-dashed border-slate-300 p-5 text-center text-xs text-slate-500 dark:border-slate-700">
                      No connections
                    </div>
                  )}

                  {items.map((record) => (
                    <article
                      key={record.id}
                      className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-700 dark:bg-slate-900"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <button
                          onClick={() => openEdit(record)}
                          className="text-left text-sm font-semibold hover:text-indigo-600"
                        >
                          {record.founder_name}
                        </button>

                        <Link
                          to={`/founders/${record.founder_id}`}
                          title="View founder dossier"
                          className="text-indigo-600"
                        >
                          <ArrowUpRight size={16} />
                        </Link>
                      </div>

                      <p className="mt-1 text-xs text-slate-500">
                        {record.founder_role}
                      </p>

                      <p className="mt-2 text-sm font-medium">
                        {record.startup_name}
                      </p>

                      {record.notes && (
                        <p className="mt-3 line-clamp-3 text-xs leading-5 text-slate-500">
                          {record.notes}
                        </p>
                      )}

                      {record.next_action && (
                        <div className="mt-3 rounded-lg bg-slate-50 p-3 dark:bg-slate-800">
                          <p className="text-xs font-semibold">
                            Next action
                          </p>

                          <p className="mt-1 text-xs leading-5 text-slate-500">
                            {record.next_action}
                          </p>
                        </div>
                      )}

                      <p className="mt-3 flex items-center gap-1 text-xs text-slate-500">
                        <Clock size={13} />
                        {formatDate(record.next_action_due)}
                      </p>

                      <select
                        className="input-field mt-3 text-xs"
                        value={record.stage}
                        disabled={busy}
                        aria-label={`Stage for ${record.founder_name}`}
                        onChange={(event) =>
                          changeStage(record, event.target.value)
                        }
                      >
                        {STAGES.map((option) => (
                          <option
                            key={option.value}
                            value={option.value}
                          >
                            {option.label}
                          </option>
                        ))}
                      </select>

                      <button
                        className="mt-3 text-xs font-medium text-indigo-600"
                        onClick={() => openEdit(record)}
                      >
                        View and edit details
                      </button>
                    </article>
                  ))}
                </div>
              </section>
            );
          })}
        </div>
      </div>

      {showForm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-slate-950/60 p-4 backdrop-blur-sm">
          <div
            role="dialog"
            aria-modal="true"
            aria-label="Connection details"
            className="surface-card max-h-[90vh] w-full max-w-xl overflow-y-auto shadow-2xl"
          >
            <div className="flex items-center justify-between">
              <h3 className="text-xl font-bold">
                {editing
                  ? "Edit connection"
                  : "Add a connection"}
              </h3>

              <button
                onClick={closeForm}
                disabled={busy}
                aria-label="Close dialog"
              >
                <X size={22} />
              </button>
            </div>

            <div className="mt-5 space-y-4">
              <div>
                <label className="field-label">
                  Founder
                </label>

                {editing ? (
                  <div className="rounded-lg bg-slate-100 p-3 text-sm dark:bg-slate-800">
                    {editing.founder_name}
                    {" · "}
                    {editing.startup_name}
                  </div>
                ) : (
                  <select
                    className="input-field"
                    value={form.founder_id}
                    onChange={(event) =>
                      updateField(
                        "founder_id",
                        event.target.value
                      )
                    }
                  >
                    <option value="">
                      Select a founder
                    </option>

                    {availableFounders.map((founder) => (
                      <option
                        key={founder.id}
                        value={founder.id}
                      >
                        {founder.full_name}
                        {" — "}
                        {founder.startup?.name || ""}
                      </option>
                    ))}
                  </select>
                )}
              </div>

              <div>
                <label className="field-label">
                  Current stage
                </label>

                <select
                  className="input-field"
                  value={form.stage}
                  onChange={(event) =>
                    updateField("stage", event.target.value)
                  }
                >
                  {STAGES.map((stage) => (
                    <option
                      key={stage.value}
                      value={stage.value}
                    >
                      {stage.label}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="field-label">
                  Interaction notes
                </label>

                <textarea
                  className="input-field"
                  rows={4}
                  maxLength={5000}
                  placeholder="Record relevant conversation details..."
                  value={form.notes}
                  onChange={(event) =>
                    updateField("notes", event.target.value)
                  }
                />
              </div>

              <div>
                <label className="field-label">
                  Next action
                </label>

                <input
                  className="input-field"
                  maxLength={500}
                  placeholder="Prepare for a meeting..."
                  value={form.next_action}
                  onChange={(event) =>
                    updateField(
                      "next_action",
                      event.target.value
                    )
                  }
                />
              </div>

              <div>
                <label className="field-label">
                  Next action due date
                </label>

                <input
                  type="datetime-local"
                  className="input-field"
                  value={form.next_action_due}
                  onChange={(event) =>
                    updateField(
                      "next_action_due",
                      event.target.value
                    )
                  }
                />
              </div>

              {editing && (
                <div className="border-t border-slate-200 pt-4 dark:border-slate-700">
                  <h4 className="flex items-center gap-2 text-sm font-semibold">
                    <Clock size={16} />
                    Stage history
                  </h4>

                  <div className="mt-3 space-y-3">
                    {editing.status_history.map(
                      (entry, index) => (
                        <div
                          key={index}
                          className="rounded-lg bg-slate-50 p-3 dark:bg-slate-800"
                        >
                          <p className="text-xs font-medium">
                            {entry.from
                              ? stageLabel(entry.from)
                              : "Added"}
                            {" → "}
                            {stageLabel(entry.to)}
                          </p>

                          <p className="mt-1 text-xs text-slate-500">
                            {formatDate(entry.timestamp)}
                            {" · "}
                            {entry.source}
                          </p>
                        </div>
                      )
                    )}
                  </div>
                </div>
              )}

              <div className="flex flex-wrap justify-end gap-3 border-t border-slate-200 pt-4 dark:border-slate-700">
                {editing && (
                  <button
                    className="mr-auto rounded-lg p-3 text-red-500"
                    disabled={busy}
                    onClick={() => removeRecord(editing)}
                    aria-label="Remove connection"
                  >
                    <Trash2 size={18} />
                  </button>
                )}

                <button
                  className="btn-secondary"
                  disabled={busy}
                  onClick={closeForm}
                >
                  Cancel
                </button>

                <button
                  className="btn-primary"
                  disabled={
                    busy || (!editing && !form.founder_id)
                  }
                  onClick={saveRecord}
                >
                  <Save size={17} />

                  {busy
                    ? "Saving..."
                    : editing
                    ? "Save changes"
                    : "Add connection"}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}