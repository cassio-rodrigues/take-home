"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { apiFetch, getToken, ApiError, Conversation } from "@/lib/api";

function CategoryBadge({ category }: { category: string | null }) {
  const cls = category ?? "default";
  return <span className={`badge ${cls}`}>{category ?? "pending"}</span>;
}

export default function ConversationsPage() {
  const router = useRouter();
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [showSimulate, setShowSimulate] = useState(false);

  async function load() {
    try {
      const data = await apiFetch<Conversation[]>("/conversations");
      setConversations(data);
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        router.push("/login");
        return;
      }
      setError(err instanceof Error ? err.message : "Failed to load conversations");
    }
  }

  useEffect(() => {
    if (!getToken()) {
      router.push("/login");
      return;
    }
    load();
    const interval = setInterval(load, 3000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div>
      <div className="row" style={{ justifyContent: "space-between", marginBottom: 16 }}>
        <h1>Conversations</h1>
        <button className="secondary" onClick={() => setShowSimulate((s) => !s)}>
          {showSimulate ? "Close" : "Simulate inbound email"}
        </button>
      </div>

      {error && <div className="error-box">{error}</div>}
      {showSimulate && <SimulatePanel onDone={() => setShowSimulate(false)} />}

      {conversations.length === 0 && (
        <p className="muted">
          No conversations yet. Use &quot;Simulate inbound email&quot; to trigger the event flow end-to-end.
        </p>
      )}

      {conversations.map((c) => (
        <Link key={c.conversation_id} href={`/conversations/${c.conversation_id}`}>
          <div className="card">
            <div className="row" style={{ justifyContent: "space-between" }}>
              <strong>{c.subject}</strong>
              <CategoryBadge category={c.category} />
            </div>
            <div className="muted">
              {c.from_address} &rarr; {c.account_email}
            </div>
            <p style={{ margin: "10px 0 0" }}>{c.last_email_body.slice(0, 140)}</p>
            <div className="muted" style={{ marginTop: 8 }}>
              status: {c.status} {c.draft_id ? "· draft ready" : ""}
            </div>
          </div>
        </Link>
      ))}
    </div>
  );
}

function SimulatePanel({ onDone }: { onDone: () => void }) {
  const [accountEmail, setAccountEmail] = useState("demo@revreply.dev");
  const [fromAddress, setFromAddress] = useState("prospect@example.com");
  const [subject, setSubject] = useState("Re: Your product");
  const [body, setBody] = useState("This looks interesting, sounds good — can we set up a meeting?");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await apiFetch("/accounts/connect", {
        method: "POST",
        body: JSON.stringify({ account_email: accountEmail }),
      });
      await apiFetch("/accounts/simulate-email", {
        method: "POST",
        body: JSON.stringify({ account_email: accountEmail, from_address: fromAddress, subject, body }),
      });
      onDone();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to simulate email");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h3>Simulate inbound email</h3>
      <p className="muted">
        No real Gmail credentials needed — this connects a mock account and injects an email, exercising the full
        event chain (classification &rarr; projection &rarr; rules &rarr; draft).
      </p>
      {error && <div className="error-box">{error}</div>}
      <form onSubmit={handleSubmit}>
        <label>Connected Gmail account</label>
        <input value={accountEmail} onChange={(e) => setAccountEmail(e.target.value)} />
        <label>From</label>
        <input value={fromAddress} onChange={(e) => setFromAddress(e.target.value)} />
        <label>Subject</label>
        <input value={subject} onChange={(e) => setSubject(e.target.value)} />
        <label>Body</label>
        <textarea value={body} onChange={(e) => setBody(e.target.value)} />
        <div style={{ marginTop: 16 }}>
          <button type="submit" disabled={loading}>
            {loading ? "Sending..." : "Send simulated email"}
          </button>
        </div>
      </form>
    </div>
  );
}
