"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch, getToken, DeadLetter } from "@/lib/api";

export default function FailuresPage() {
  const router = useRouter();
  const [deadLetters, setDeadLetters] = useState<DeadLetter[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    const data = await apiFetch<DeadLetter[]>("/dead-letters");
    setDeadLetters(data);
  }

  useEffect(() => {
    if (!getToken()) {
      router.push("/login");
      return;
    }
    load().catch((err) => setError(err instanceof Error ? err.message : "Failed to load"));
  }, []);

  async function retry(id: string) {
    setError(null);
    try {
      await apiFetch(`/dead-letters/${id}/retry`, { method: "POST" });
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to retry");
    }
  }

  return (
    <div>
      <h1>Failure Management</h1>
      <p className="muted">
        Every service publishes failed events to its own DLQ topic; this service consumes all of them centrally.
      </p>
      {error && <div className="error-box">{error}</div>}

      {deadLetters.length === 0 ? (
        <p className="muted">No failures recorded.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Service</th>
              <th>Original topic</th>
              <th>Error</th>
              <th>Status</th>
              <th>Created</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {deadLetters.map((d) => (
              <tr key={d.id}>
                <td>{d.service}</td>
                <td>{d.original_topic}</td>
                <td>{d.error}</td>
                <td>{d.status}</td>
                <td>{d.created_at ? new Date(d.created_at).toLocaleString() : ""}</td>
                <td>
                  {d.status === "open" && (
                    <button className="secondary" onClick={() => retry(d.id)}>
                      Retry
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
