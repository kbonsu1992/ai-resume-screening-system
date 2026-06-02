import { FormEvent, useCallback, useEffect, useState } from "react";
import type { HealthResponse, KeywordScreenResult, KeywordScreeningResponse } from "./types";

export default function App() {
  const [jobTitle, setJobTitle] = useState("");
  const [keywords, setKeywords] = useState("");
  const [matchMode, setMatchMode] = useState<"all" | "any">("all");
  const [sendRejectionEmails, setSendRejectionEmails] = useState(true);
  const [files, setFiles] = useState<File[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [results, setResults] = useState<KeywordScreeningResponse | null>(null);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [dragOver, setDragOver] = useState(false);

  useEffect(() => {
    fetch("/health")
      .then((r) => r.json())
      .then((data: HealthResponse) => {
        setHealth(data);
        if (!data.email_enabled) setSendRejectionEmails(false);
      })
      .catch(() => setHealth(null));
  }, []);

  const addFiles = useCallback((incoming: FileList | File[]) => {
    const allowed = [".pdf", ".docx", ".txt"];
    const next = [...files];
    for (const file of Array.from(incoming)) {
      const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
      if (!allowed.includes(ext)) continue;
      if (!next.some((f) => f.name === file.name && f.size === file.size)) {
        next.push(file);
      }
    }
    setFiles(next);
  }, [files]);

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    addFiles(e.dataTransfer.files);
  };

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setResults(null);

    const keywordList = keywords
      .split(/[,;\n]+/)
      .map((k) => k.trim())
      .filter(Boolean);

    if (keywordList.length === 0) {
      setError("Enter at least one required keyword.");
      return;
    }
    if (files.length === 0) {
      setError("Upload at least one resume (PDF, DOCX, or TXT).");
      return;
    }
    if (sendRejectionEmails && health && !health.email_enabled) {
      setError("Configure SMTP in backend/.env to send rejection emails, or uncheck automatic emails.");
      return;
    }

    const form = new FormData();
    form.append("keywords", keywords.trim());
    form.append("match_mode", matchMode);
    form.append("send_rejection_emails", String(sendRejectionEmails));
    if (jobTitle.trim()) form.append("job_title", jobTitle.trim());
    for (const file of files) form.append("resumes", file);

    setLoading(true);
    try {
      const res = await fetch("/api/screen/keywords", { method: "POST", body: form });
      const data = await res.json();
      if (!res.ok) {
        const detail = data.detail;
        const message = Array.isArray(detail)
          ? detail.map((d: { msg: string }) => d.msg).join(", ")
          : detail ?? "Screening failed.";
        throw new Error(message);
      }
      setResults(data as KeywordScreeningResponse);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header>
        <h1>AI Resume Screening</h1>
        <p>
          Define required keywords to accept or reject resumes automatically.
          Rejected applicants receive an email extracted from their resume.
        </p>
        <div className="badges">
          {health?.email_enabled && (
            <span className="badge email-on">Rejection emails enabled</span>
          )}
          {health && !health.email_enabled && (
            <span className="badge">SMTP not configured — emails disabled</span>
          )}
        </div>
      </header>

      <form onSubmit={onSubmit} className="layout">
        <div className="card">
          <h2>Screening rules</h2>
          <label htmlFor="title">Job title (used in rejection emails)</label>
          <input
            id="title"
            type="text"
            placeholder="e.g. Senior Python Developer"
            value={jobTitle}
            onChange={(e) => setJobTitle(e.target.value)}
          />

          <label htmlFor="keywords">Required keywords</label>
          <textarea
            id="keywords"
            className="keywords-input"
            placeholder="python, fastapi, sql&#10;One per line or comma-separated"
            value={keywords}
            onChange={(e) => setKeywords(e.target.value)}
            required
          />
          <p className="hint">
            Resumes are checked against these terms. Matching is case-insensitive.
          </p>

          <fieldset className="match-mode">
            <legend>Match rule</legend>
            <label>
              <input
                type="radio"
                name="match_mode"
                value="all"
                checked={matchMode === "all"}
                onChange={() => setMatchMode("all")}
              />
              All keywords required (reject if any missing)
            </label>
            <label>
              <input
                type="radio"
                name="match_mode"
                value="any"
                checked={matchMode === "any"}
                onChange={() => setMatchMode("any")}
              />
              Any keyword (accept if at least one found)
            </label>
          </fieldset>

          <label className="checkbox-row">
            <input
              type="checkbox"
              checked={sendRejectionEmails}
              disabled={!health?.email_enabled}
              onChange={(e) => setSendRejectionEmails(e.target.checked)}
            />
            Send automated rejection email to rejected applicants
          </label>
        </div>

        <div className="card">
          <h2>Resumes</h2>
          <div
            className={`file-zone ${dragOver ? "dragover" : ""}`}
            onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
            onDragLeave={() => setDragOver(false)}
            onDrop={onDrop}
          >
            Drag & drop PDF, DOCX, or TXT files here
            <br />
            <label className="browse-link">
              or browse
              <input
                type="file"
                accept=".pdf,.docx,.txt"
                multiple
                hidden
                onChange={(e) => e.target.files && addFiles(e.target.files)}
              />
            </label>
          </div>
          {files.length > 0 && (
            <ul className="file-list">
              {files.map((f, i) => (
                <li key={`${f.name}-${i}`}>
                  <span>{f.name}</span>
                  <button type="button" onClick={() => setFiles(files.filter((_, j) => j !== i))}>
                    Remove
                  </button>
                </li>
              ))}
            </ul>
          )}
          <div className="actions">
            <button type="submit" className="btn-primary" disabled={loading}>
              {loading && <span className="spinner" />}
              {loading ? "Screening…" : "Screen & notify"}
            </button>
            <button
              type="button"
              className="btn-ghost"
              onClick={() => {
                setFiles([]);
                setResults(null);
                setError(null);
              }}
            >
              Clear
            </button>
          </div>
          {error && <p className="error">{error}</p>}
        </div>

        <div className="card results-panel">
          <div className="results-header">
            <h2>Results</h2>
            {results && (
              <span className="summary-counts">
                <span className="count accepted">{results.accepted_count} accepted</span>
                <span className="count rejected">{results.rejected_count} rejected</span>
              </span>
            )}
          </div>
          {!results && !loading && (
            <div className="empty-state">
              Accepted and rejected candidates will appear here.
            </div>
          )}
          {loading && (
            <div className="empty-state">
              <span className="spinner" /> Checking keywords and sending emails…
            </div>
          )}
          {results && results.results.length > 0 && (
            <div className="candidate-grid">
              {results.results.map((r: KeywordScreenResult) => (
                <article
                  key={r.filename}
                  className={`candidate-card status-${r.status}`}
                >
                  <div className="candidate-header">
                    <h3>{r.filename}</h3>
                    <span className={`status-pill ${r.status}`}>
                      {r.status === "accepted" ? "Accepted" : "Rejected"}
                    </span>
                  </div>

                  {r.applicant_email && (
                    <p className="applicant-email">{r.applicant_email}</p>
                  )}
                  {!r.applicant_email && r.status === "rejected" && (
                    <p className="applicant-email missing">No email found on resume</p>
                  )}

                  {r.matched_keywords.length > 0 && (
                    <>
                      <p className="section-label">Matched</p>
                      <div className="tags">
                        {r.matched_keywords.map((k) => (
                          <span key={k} className="tag strength">{k}</span>
                        ))}
                      </div>
                    </>
                  )}
                  {r.missing_keywords.length > 0 && (
                    <>
                      <p className="section-label">Missing</p>
                      <div className="tags">
                        {r.missing_keywords.map((k) => (
                          <span key={k} className="tag gap">{k}</span>
                        ))}
                      </div>
                    </>
                  )}

                  {r.status === "rejected" && sendRejectionEmails && (
                    <p className={`email-status ${r.rejection_email_sent ? "sent" : "failed"}`}>
                      {r.rejection_email_sent
                        ? "Rejection email sent"
                        : r.rejection_email_error ?? "Email not sent"}
                    </p>
                  )}
                </article>
              ))}
            </div>
          )}
        </div>
      </form>
    </div>
  );
}
