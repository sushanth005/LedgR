import { useInterfaceLanguage } from "@/lib/interfaceLanguage";
import { useState, type FormEvent } from "react";
import { api } from "@/api";
import { useAuth } from "@/contexts/AuthContext";

export function SettingsPage() {
  const { label } = useInterfaceLanguage();
  const { session, refresh } = useAuth();
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true);
    setStatus("");
    try {
      await api.updateProfile(String(form.get("name")).trim(), String(form.get("locale")));
      await refresh();
      setStatus("saved");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Could not save profile.");
    } finally {
      setBusy(false);
    }
  }

  async function download() {
    setBusy(true);
    setStatus("");
    try {
      const payload = await api.exportWorkspace();
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "ledgr-workspace.json";
      link.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Could not export workspace.");
    } finally {
      setBusy(false);
    }
  }

  const control = "mt-1 block min-h-11 w-full rounded-lg border bg-white px-3";
  return (
    <section className="mx-auto max-w-xl space-y-5 rounded-xl bg-white p-5">
      <h1 className="text-xl font-bold text-navy-900">{label("Settings")}</h1>
      <form onSubmit={save} className="space-y-3">
        <label className="block text-sm">{label("Business name")}
          <input className={control} defaultValue={session?.business_name} name="name" required maxLength={100} />
        </label>
        <label className="block text-sm">{label("Preferred language")}
          <select className={control} name="locale" defaultValue={session?.locale.split("-")[0]}>
            <option value="en">English</option>
            <option value="te">తెలుగు</option>
            <option value="hi">हिन्दी</option>
          </select>
        </label>
        <button className="min-h-11 rounded-lg bg-navy-900 px-4 text-white disabled:opacity-50"
          type="submit" disabled={busy}>{label("Save profile")}</button>
      </form>
      <button className="min-h-11 rounded-lg border px-4 disabled:opacity-50" type="button"
        onClick={download} disabled={busy}>{label("Download workspace JSON")}</button>
      {status && <p className="text-sm" role="status">{status === "saved" ? label("Profile saved.") : status}</p>}
    </section>
  );
}
