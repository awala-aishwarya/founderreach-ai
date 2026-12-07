import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import {
  Mail,
  Sparkles,
  Save,
  Send,
  ShieldCheck,
  RefreshCw,
  Trash2,
  CheckCircle2,
  Clock,
  Loader2,
} from "lucide-react";
import toast from "react-hot-toast";

import api, { getErrorMessage } from "../services/api";
import { useAuth } from "../context/AuthContext";
import Loading from "../components/ui/Loading";
import EmptyState from "../components/ui/EmptyState";

interface Draft {
  id: number;
  founder_id: number;
  founder_name?: string;
  startup_name?: string;
  subject: string;
  body: string;
  tone: string;
  status: string;
  draft_type: string;
  version: number;
  personalization_evidence: unknown[];
  quality_checks: {
    score?: number;
    [key: string]: unknown;
  };
  version_history: unknown[];
  approved_at: string | null;
  created_at: string;
}

interface OutreachEvent {
  id: number;
  draft_id: number;
  recipient: string;
  event_type: string;
  is_test: boolean;
  details: string;
  created_at: string;
}

interface Configuration {
  test_mode: boolean;
  test_recipient_configured: boolean;
  smtp_configured: boolean;
  founder_delivery_enabled: boolean;
  demo_simulation_available: boolean;
}

function asList<T>(data: unknown): T[] {
  if (Array.isArray(data)) return data;

  if (data && typeof data === "object") {
    const record = data as Record<string, unknown>;

    for (const key of ["items", "drafts", "events"]) {
      if (Array.isArray(record[key])) {
        return record[key] as T[];
      }
    }
  }

  return [];
}

function evidenceText(value: unknown): string {
  if (typeof value === "string") return value;

  if (value && typeof value === "object") {
    return Object.entries(value)
      .map(([key, item]) =>
        `${key.replaceAll("_", " ")}: ${
          typeof item === "object"
            ? JSON.stringify(item)
            : String(item)
        }`
      )
      .join(" · ");
  }

  return String(value);
}

export default function MessagesPage() {
  const { user } = useAuth();
  const [params, setParams] = useSearchParams();

  const selectedId = Number(params.get("draft")) || null;

  const [drafts, setDrafts] = useState<Draft[]>([]);
  const [events, setEvents] = useState<OutreachEvent[]>([]);
  const [config, setConfig] = useState<Configuration | null>(null);
  const [selected, setSelected] = useState<Draft | null>(null);

  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [tone, setTone] = useState("professional");
  const [tab, setTab] = useState("all");

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const editable =
    selected?.status === "draft" ||
    selected?.status === "approved";

  const dirty = Boolean(
    selected &&
      (subject !== selected.subject ||
        body !== selected.body)
  );

  function populate(draft: Draft) {
    setSelected(draft);
    setSubject(draft.subject);
    setBody(draft.body);
    setTone(draft.tone);
  }

  async function loadWorkspace() {
    setLoading(true);
    setError("");

    try {
      const [draftResult, eventResult, configResult] =
        await Promise.all([
          api.get("/outreach/drafts"),
          api.get("/outreach/events"),
          api.get("/outreach/configuration"),
        ]);

      const items = asList<Draft>(draftResult.data);

      setDrafts(items);
      setEvents(asList<OutreachEvent>(eventResult.data));
      setConfig(configResult.data);

      const id = selectedId || items[0]?.id;

      if (id) {
        const result = await api.get(
          `/outreach/drafts/${id}`
        );

        populate(result.data);
      } else {
        setSelected(null);
      }
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadWorkspace();
  }, [selectedId]);

  function selectDraft(id: number) {
    if (dirty && !window.confirm("Discard unsaved changes?")) {
      return;
    }

    setParams({ draft: String(id) });
  }

  async function refreshData(id: number) {
    const [detail, list, history] = await Promise.all([
      api.get(`/outreach/drafts/${id}`),
      api.get("/outreach/drafts"),
      api.get("/outreach/events"),
    ]);

    populate(detail.data);
    setDrafts(asList<Draft>(list.data));
    setEvents(asList<OutreachEvent>(history.data));
  }

  async function runAction(
    action: () => Promise<void>
  ) {
    setBusy(true);

    try {
      await action();
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  async function saveDraft() {
    if (!selected || !editable) return;

    await runAction(async () => {
      await api.patch(
        `/outreach/drafts/${selected.id}`,
        { subject, body }
      );

      await refreshData(selected.id);
      toast.success("Draft saved.");
    });
  }

  async function regenerate() {
    if (!selected || !editable) return;

    if (!window.confirm(
      "Regenerate this email? The current saved version will remain in its version history."
    )) return;

    await runAction(async () => {
      await api.post(
        `/outreach/drafts/${selected.id}/regenerate`,
        { tone }
      );

      await refreshData(selected.id);
      toast.success("Email regenerated. Review before approval.");
    });
  }

  async function approve() {
  if (!selected || dirty) return;

  await runAction(async () => {
    await api.post(
      `/outreach/drafts/${selected.id}/approve`,
      {
        confirm: true,
      }
    );

    await refreshData(selected.id);
    toast.success("Draft approved.");
  });
}

  async function send() {
    if (!selected || dirty || selected.status !== "approved") {
      return;
    }

    const message = user?.is_demo
      ? "Simulate this delivery? No actual email will be sent."
      : "Send this email only to the configured test recipient? No founder will receive it.";

    if (!window.confirm(message)) return;

    await runAction(async () => {
      const { data } = await api.post(
        `/outreach/drafts/${selected.id}/send`,
        { confirm: true }
      );

      await refreshData(selected.id);

      toast.success(
        data.message || "Delivery workflow completed."
      );
    });
  }

  async function removeDraft() {
    if (!selected || !editable) return;

    if (!window.confirm("Delete this draft permanently?")) {
      return;
    }

    await runAction(async () => {
      await api.delete(`/outreach/drafts/${selected.id}`);

      setSelected(null);
      setParams({});
      await loadWorkspace();

      toast.success("Draft deleted.");
    });
  }

  const filtered = drafts.filter((draft) => {
    if (tab === "all") return true;

    if (tab === "drafts") {
      return ["draft", "approved"].includes(draft.status);
    }

    return !["draft", "approved"].includes(draft.status);
  });

  const selectedEvents = events.filter(
    (event) => event.draft_id === selected?.id
  );

  const canSend = Boolean(
    selected?.status === "approved" &&
    !dirty &&
    config?.test_mode &&
    (
      user?.is_demo
        ? config.demo_simulation_available
        : config.smtp_configured &&
          config.test_recipient_configured
    )
  );

  if (loading) {
    return <Loading message="Loading outreach workspace..." />;
  }

  if (error) {
    return (
      <div className="surface-card">
        <EmptyState
          title="Unable to load messages"
          description={error}
          action={
            <button
              className="btn-primary"
              onClick={loadWorkspace}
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
            Outreach messages
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Create meaningful introductions, review your
            drafts and manage outreach activity.
          </p>
        </div>

        <Link to="/discover" className="btn-primary">
          <Sparkles size={18} />
          New personalized email
        </Link>
      </div>

      <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-4 dark:border-emerald-900 dark:bg-emerald-500/10">
        <div className="flex items-center gap-2 font-semibold text-emerald-700 dark:text-emerald-400">
          <ShieldCheck size={20} />
          Safe outreach mode
        </div>

        <p className="mt-2 text-sm text-emerald-700 dark:text-emerald-300">
          {user?.is_demo
            ? "Demo deliveries are simulated. No actual emails are sent."
            : "Emails can only be delivered to the configured test recipient."}
          {" "}Actual founder delivery is disabled.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        {[
          ["Total messages", drafts.length],
          [
            "Awaiting review",
            drafts.filter((item) => item.status === "draft").length,
          ],
          [
            "Delivery events",
            events.filter((item) =>
              ["simulated_send", "test_send"].includes(item.event_type)
            ).length,
          ],
        ].map(([label, value]) => (
          <div key={label} className="surface-card">
            <Mail size={21} className="text-indigo-600" />

            <p className="mt-3 text-3xl font-bold">
              {value}
            </p>

            <p className="mt-1 text-sm text-slate-500">
              {label}
            </p>
          </div>
        ))}
      </div>

      <div className="grid items-start gap-5 xl:grid-cols-4">
        <aside className="surface-card xl:col-span-1">
          <h3 className="font-semibold">Your messages</h3>

          <div className="my-4 flex flex-wrap gap-2">
            {[
              ["all", "All"],
              ["drafts", "Drafts"],
              ["outbox", "Outbox"],
            ].map(([value, label]) => (
              <button
                key={value}
                onClick={() => setTab(value)}
                className={`rounded-lg px-3 py-2 text-xs font-medium ${
                  tab === value
                    ? "bg-indigo-600 text-white"
                    : "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300"
                }`}
              >
                {label}
              </button>
            ))}
          </div>

          <div className="max-h-[650px] space-y-3 overflow-y-auto">
            {filtered.length === 0 && (
              <p className="py-6 text-center text-sm text-slate-500">
                No messages in this view.
              </p>
            )}

            {filtered.map((draft) => (
              <button
                key={draft.id}
                onClick={() => selectDraft(draft.id)}
                className={`w-full rounded-xl border p-3 text-left ${
                  selected?.id === draft.id
                    ? "border-indigo-500 bg-indigo-50 dark:bg-indigo-500/10"
                    : "border-slate-200 dark:border-slate-700"
                }`}
              >
                <p className="text-sm font-semibold">
                  {draft.subject}
                </p>

                <p className="mt-2 text-xs text-slate-500">
                  {draft.founder_name || `Founder #${draft.founder_id}`}
                  {draft.startup_name
                    ? ` · ${draft.startup_name}`
                    : ""}
                </p>

                <div className="mt-3 flex justify-between gap-2">
                  <span className="rounded-full bg-indigo-100 px-2 py-1 text-xs capitalize text-indigo-700">
                    {draft.status.replaceAll("_", " ")}
                  </span>

                  <span className="text-xs text-slate-400">
                    v{draft.version}
                  </span>
                </div>
              </button>
            ))}
          </div>
        </aside>

        <main className="space-y-5 xl:col-span-2">
          {!selected ? (
            <div className="surface-card">
              <EmptyState
                title="No email selected"
                description="Discover a founder and generate your first personalized introduction."
                action={
                  <Link to="/discover" className="btn-primary">
                    Discover founders
                  </Link>
                }
              />
            </div>
          ) : (
            <>
              <section className="surface-card">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h3 className="text-lg font-semibold">
                      Email editor
                    </h3>

                    <p className="mt-1 text-xs text-slate-500">
                      Version {selected.version}
                      {" · "}
                      {selected.status.replaceAll("_", " ")}
                    </p>
                  </div>

                  <Link
                    to={`/founders/${selected.founder_id}`}
                    className="btn-secondary"
                  >
                    Founder dossier
                  </Link>
                </div>

                <div className="mt-5">
                  <label className="field-label">
                    Subject
                  </label>

                  <input
                    className="input-field"
                    value={subject}
                    maxLength={255}
                    disabled={!editable || busy}
                    onChange={(event) =>
                      setSubject(event.target.value)
                    }
                  />
                </div>

                <div className="mt-5">
                  <label className="field-label">
                    Email body
                  </label>

                  <textarea
                    className="input-field resize-y leading-7"
                    rows={17}
                    value={body}
                    disabled={!editable || busy}
                    onChange={(event) =>
                      setBody(event.target.value)
                    }
                  />

                  <p className="mt-2 text-xs text-slate-500">
                    {body.trim()
                      ? body.trim().split(/\s+/).length
                      : 0} words
                    {dirty ? " · Unsaved changes" : ""}
                  </p>
                </div>

                {editable && (
                  <>
                    <div className="mt-5 flex flex-wrap gap-3">
                      <select
                        value={tone}
                        disabled={busy}
                        onChange={(event) =>
                          setTone(event.target.value)
                        }
                        className="input-field max-w-48"
                      >
                        <option value="professional">
                          Professional
                        </option>
                        <option value="friendly">
                          Friendly
                        </option>
                        <option value="concise">
                          Concise
                        </option>
                      </select>

                      <button
                        className="btn-secondary"
                        onClick={regenerate}
                        disabled={busy}
                      >
                        <RefreshCw size={16} />
                        Regenerate
                      </button>
                    </div>

                    <div className="mt-5 flex flex-wrap gap-3 border-t border-slate-200 pt-5 dark:border-slate-700">
                      <button
                        onClick={saveDraft}
                        disabled={busy || !dirty}
                        className="btn-secondary"
                      >
                        <Save size={17} />
                        Save changes
                      </button>

                      <button
                        onClick={approve}
                        disabled={
                          busy ||
                          dirty ||
                          selected.status === "approved"
                        }
                        className="btn-primary"
                      >
                        <CheckCircle2 size={17} />
                        {selected.status === "approved"
                          ? "Approved"
                          : "Approve draft"}
                      </button>

                      <button
                        onClick={send}
                        disabled={busy || !canSend}
                        className="btn-primary"
                      >
                        {busy ? (
                          <Loader2
                            size={17}
                            className="animate-spin"
                          />
                        ) : (
                          <Send size={17} />
                        )}

                        {user?.is_demo
                          ? "Simulate delivery"
                          : "Send test email"}
                      </button>

                      <button
                        onClick={removeDraft}
                        disabled={busy}
                        className="rounded-lg p-3 text-red-500 hover:bg-red-50"
                        aria-label="Delete draft"
                      >
                        <Trash2 size={18} />
                      </button>
                    </div>

                    {!user?.is_demo &&
                      !config?.smtp_configured && (
                        <p className="mt-4 text-xs text-amber-600">
                          SMTP test delivery is not configured.
                          Configure the backend test mailbox
                          before attempting delivery.
                        </p>
                      )}
                  </>
                )}

                {!editable && (
                  <div className="mt-5 rounded-xl bg-emerald-50 p-4 text-sm text-emerald-700 dark:bg-emerald-500/10 dark:text-emerald-300">
                    This message is locked following its
                    delivery workflow. Review its history below.
                  </div>
                )}
              </section>

              <section className="surface-card">
                <h3 className="flex items-center gap-2 font-semibold">
                  <Clock size={19} />
                  Delivery history
                </h3>

                {selectedEvents.length === 0 ? (
                  <p className="mt-4 text-sm text-slate-500">
                    No delivery events recorded.
                  </p>
                ) : (
                  <div className="mt-4 space-y-3">
                    {selectedEvents.map((event) => (
                      <div
                        key={event.id}
                        className="rounded-xl bg-slate-50 p-4 dark:bg-slate-800"
                      >
                        <p className="text-sm font-semibold capitalize">
                          {event.event_type.replaceAll("_", " ")}
                        </p>

                        <p className="mt-2 text-sm text-slate-500">
                          {event.details}
                        </p>

                        <p className="mt-2 text-xs text-slate-500">
                          Recipient: {event.recipient}
                        </p>

                        <p className="mt-2 text-xs text-slate-400">
                          {event.created_at}
                        </p>
                      </div>
                    ))}
                  </div>
                )}
              </section>
            </>
          )}
        </main>

        <aside className="space-y-5">
          {selected && (
            <>
              <section className="surface-card">
                <h3 className="flex items-center gap-2 font-semibold">
                  <ShieldCheck
                    size={20}
                    className="text-emerald-600"
                  />
                  Draft quality
                </h3>

                <p className="mt-4 text-4xl font-bold text-indigo-600">
                  {selected.quality_checks?.score ?? 0}%
                </p>

                <p className="mt-2 text-xs text-slate-500">
                  Automated heuristic quality assessment
                  of the saved draft.
                </p>

                <div className="mt-4 h-2 rounded-full bg-slate-100 dark:bg-slate-800">
                  <div
                    className="h-full rounded-full bg-indigo-600"
                    style={{
                      width: `${Math.min(
                        100,
                        Math.max(
                          0,
                          selected.quality_checks?.score ?? 0
                        )
                      )}%`,
                    }}
                  />
                </div>

                <p className="mt-4 text-xs leading-5 text-slate-500">
                  Quality scores do not guarantee factual
                  accuracy or recipient engagement.
                </p>
              </section>

              <section className="surface-card">
                <h3 className="flex items-center gap-2 font-semibold">
                  <Sparkles
                    size={19}
                    className="text-indigo-600"
                  />
                  Personalization evidence
                </h3>

                <div className="mt-4 space-y-3">
                  {(selected.personalization_evidence || [])
                    .map((item, index) => (
                      <div
                        key={index}
                        className="break-words rounded-lg bg-indigo-50 p-3 text-xs leading-6 text-indigo-800 dark:bg-indigo-500/10 dark:text-indigo-300"
                      >
                        {evidenceText(item)}
                      </div>
                    ))}
                </div>
              </section>

              <section className="surface-card">
                <h3 className="flex items-center gap-2 font-semibold">
                  <Clock size={19} />
                  Version history
                </h3>

                <p className="mt-3 text-sm text-slate-500">
                  Current version: {selected.version}
                </p>

                <p className="mt-2 text-sm text-slate-500">
                  Previous versions:{" "}
                  {selected.version_history?.length || 0}
                </p>

                {(selected.version_history || [])
                  .map((item, index) => (
                    <details
                      key={index}
                      className="mt-3 rounded-lg border border-slate-200 p-3 dark:border-slate-700"
                    >
                      <summary className="cursor-pointer text-xs font-medium">
                        Saved revision {index + 1}
                      </summary>

                      <p className="mt-3 whitespace-pre-wrap break-words text-xs leading-5 text-slate-500">
                        {evidenceText(item)}
                      </p>
                    </details>
                  ))}
              </section>
            </>
          )}
        </aside>
      </div>
    </div>
  );
}