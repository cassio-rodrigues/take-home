"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch, getToken, AutomationSettings } from "@/lib/api";

export default function SettingsPage() {
  const router = useRouter();
  const [settings, setSettings] = useState<AutomationSettings | null>(null);
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!getToken()) {
      router.push("/login");
      return;
    }
    apiFetch<AutomationSettings>("/settings")
      .then(setSettings)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load settings"));
  }, []);

  async function save() {
    if (!settings) return;
    setStatus(null);
    setError(null);
    try {
      const updated = await apiFetch<AutomationSettings>("/settings", {
        method: "PUT",
        body: JSON.stringify(settings),
      });
      setSettings(updated);
      setStatus("Settings saved — Rules Engine and Interest Classification will pick this up automatically.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save settings");
    }
  }

  if (!settings) return <p className="muted">Loading...</p>;

  return (
    <div>
      <h1>Automation Settings</h1>
      <p className="muted">Changes publish a `settings.updated` event — no service restart required.</p>

      {error && <div className="error-box">{error}</div>}
      {status && <div className="card">{status}</div>}

      <div className="card">
        <label>
          <input
            type="checkbox"
            style={{ width: "auto", marginRight: 8 }}
            checked={settings.auto_reply_enabled}
            onChange={(e) => setSettings({ ...settings, auto_reply_enabled: e.target.checked })}
          />
          Auto Reply enabled
        </label>

        <label>
          <input
            type="checkbox"
            style={{ width: "auto", marginRight: 8 }}
            checked={settings.approval_required}
            onChange={(e) => setSettings({ ...settings, approval_required: e.target.checked })}
          />
          Approval required before sending
        </label>

        <label>
          <input
            type="checkbox"
            style={{ width: "auto", marginRight: 8 }}
            checked={settings.business_hours.enabled}
            onChange={(e) =>
              setSettings({ ...settings, business_hours: { ...settings.business_hours, enabled: e.target.checked } })
            }
          />
          Restrict auto-send to business hours
        </label>

        <div className="row">
          <div style={{ flex: 1 }}>
            <label>Business hours start (UTC)</label>
            <input
              value={settings.business_hours.start}
              onChange={(e) =>
                setSettings({ ...settings, business_hours: { ...settings.business_hours, start: e.target.value } })
              }
            />
          </div>
          <div style={{ flex: 1 }}>
            <label>Business hours end (UTC)</label>
            <input
              value={settings.business_hours.end}
              onChange={(e) =>
                setSettings({ ...settings, business_hours: { ...settings.business_hours, end: e.target.value } })
              }
            />
          </div>
        </div>

        <label>Daily send limit</label>
        <input
          type="number"
          value={settings.daily_limit}
          onChange={(e) => setSettings({ ...settings, daily_limit: Number(e.target.value) })}
        />

        <label>LLM provider</label>
        <select
          value={settings.llm_provider}
          onChange={(e) => setSettings({ ...settings, llm_provider: e.target.value })}
        >
          <option value="mock">mock</option>
          <option value="openai">openai</option>
          <option value="gemini">gemini</option>
        </select>

        <label>Classification prompt template</label>
        <textarea
          value={settings.prompt_templates.classification ?? ""}
          onChange={(e) =>
            setSettings({
              ...settings,
              prompt_templates: { ...settings.prompt_templates, classification: e.target.value },
            })
          }
        />

        <div style={{ marginTop: 20 }}>
          <button onClick={save}>Save settings</button>
        </div>
      </div>
    </div>
  );
}
