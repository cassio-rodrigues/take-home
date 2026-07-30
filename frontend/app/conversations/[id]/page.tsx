"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { apiFetch, getToken, Conversation, Draft } from "@/lib/api";

export default function ConversationDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const [conversation, setConversation] = useState<Conversation | null>(null);
  const [draft, setDraft] = useState<Draft | null>(null);
  const [content, setContent] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<string | null>(null);

  async function load() {
    const c = await apiFetch<Conversation>(`/conversations/${params.id}`);
    setConversation(c);
    if (c.draft_id) {
      const d = await apiFetch<Draft>(`/drafts/${c.draft_id}`);
      setDraft(d);
      setContent(d.content);
    }
  }

  useEffect(() => {
    if (!getToken()) {
      router.push("/login");
      return;
    }
    load().catch((err) => setError(err instanceof Error ? err.message : "Failed to load"));
  }, [params.id]);

  async function saveEdit() {
    if (!draft) return;
    setStatus(null);
    setError(null);
    try {
      const updated = await apiFetch<Draft>(`/drafts/${draft.draft_id}`, {
        method: "PATCH",
        body: JSON.stringify({ content }),
      });
      setDraft(updated);
      setStatus("Draft saved.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save draft");
    }
  }

  async function sendDraft() {
    if (!draft) return;
    setStatus(null);
    setError(null);
    try {
      const updated = await apiFetch<Draft>(`/drafts/${draft.draft_id}/send`, { method: "POST" });
      setDraft(updated);
      setStatus("Email sent.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to send draft");
    }
  }

  if (!conversation) return <p className="muted">Loading...</p>;

  return (
    <div>
      <Link href="/conversations" className="muted">
        &larr; Back
      </Link>
      <h1>{conversation.subject}</h1>
      <div className="muted">
        {conversation.from_address} &rarr; {conversation.account_email}
      </div>

      <div className="card" style={{ marginTop: 16 }}>
        <h3>Original email</h3>
        <p style={{ whiteSpace: "pre-wrap" }}>{conversation.last_email_body}</p>
        <div className="row" style={{ marginTop: 12 }}>
          <span className={`badge ${conversation.category ?? "default"}`}>{conversation.category ?? "pending"}</span>
          {conversation.confidence != null && (
            <span className="muted">confidence: {(conversation.confidence * 100).toFixed(0)}%</span>
          )}
          <span className="muted">status: {conversation.status}</span>
        </div>
      </div>

      {error && <div className="error-box">{error}</div>}
      {status && <div className="card">{status}</div>}

      {draft ? (
        <div className="card">
          <h3>Draft reply</h3>
          <p className="muted">To: {draft.to_address}</p>
          <textarea value={content} onChange={(e) => setContent(e.target.value)} rows={10} />
          <div className="row" style={{ marginTop: 16 }}>
            <button className="secondary" onClick={saveEdit} disabled={draft.status === "sent"}>
              Save edits
            </button>
            <button onClick={sendDraft} disabled={draft.status === "sent"}>
              {draft.status === "sent" ? "Sent" : "Send"}
            </button>
          </div>
        </div>
      ) : (
        <p className="muted">No draft generated yet for this conversation.</p>
      )}
    </div>
  );
}
