import { useEffect, useState } from "react";
import { request } from "./api.js";

const STATUSES = ["Applied", "Interview", "Offer", "Rejected"];

export default function Tracker() {
  const [items, setItems] = useState([]);
  const [stats, setStats] = useState([]);
  const [filter, setFilter] = useState("All");
  const [form, setForm] = useState({ company: "", role: "" });
  const [jd, setJd] = useState("");
  const [info, setInfo] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function load() {
    setItems(await request("applications/"));
    setStats(await request("stats/"));
  }
  useEffect(() => { load().catch((e) => setError(e.message)); }, []);

  async function run(action) {
    try {
      setError("");
      await action();
      await load();
    } catch (e) {
      setError(e.message);
    }
  }

  const add = (e) => {
    e.preventDefault();
    run(async () => {
      await request("applications/", "POST", form);
      setForm({ company: "", role: "" });
    });
  };

  const addRound = (e, application) => {
    e.preventDefault();
    const el = e.target;
    run(async () => {
      await request("rounds/", "POST", { application, name: el.name_.value, date: el.date.value });
      el.reset();
    });
  };

  async function read() {
    setBusy(true);
    await run(async () => {
      const result = await request("extract/", "POST", { text: jd });
      setInfo(result);
      setForm({ company: result.company, role: result.role });
    });
    setBusy(false);
  }

  return (
    <main>
      <h1>Job tracker</h1>
      <button onClick={() => { localStorage.removeItem("token"); location.reload(); }}>Log out</button>

      <h2>Read a job description</h2>
      <textarea rows="4" value={jd} aria-label="job description" onChange={(e) => setJd(e.target.value)} />
      <button onClick={read} disabled={busy}>{busy ? "Reading…" : "Fill details"}</button>
      {info && (
        <p>Skills: {info.skills.join(", ")}<br />Eligibility: {info.eligibility}<br />Deadline: {info.deadline}</p>
      )}

      <h2>Applications</h2>
      <form onSubmit={add}>
        {["company", "role"].map((f) => (
          <input key={f} required placeholder={f} aria-label={f} value={form[f]}
            onChange={(e) => setForm({ ...form, [f]: e.target.value })} />
        ))}
        <button>Add application</button>
      </form>
      {error && <p role="alert">{error}</p>}
      <select value={filter} aria-label="filter by status" onChange={(e) => setFilter(e.target.value)}>
        {["All", ...STATUSES].map((s) => <option key={s}>{s}</option>)}
      </select>

      <ul>
        {items.filter((a) => filter === "All" || a.status === filter).map((a) => (
          <li key={a.id}>
            <span><b>{a.company}</b><br />{a.role}</span>
            <select value={a.status} aria-label="status"
              onChange={(e) => run(() => request(`applications/${a.id}/`, "PATCH", { status: e.target.value }))}>
              {STATUSES.map((s) => <option key={s}>{s}</option>)}
            </select>
            <button onClick={() => run(() => request(`applications/${a.id}/`, "DELETE"))}>Delete</button>
            <div style={{ width: "100%" }}>
              {a.rounds.map((r) => <div key={r.id}>{r.name}, {r.date}</div>)}
              <form onSubmit={(e) => addRound(e, a.id)}>
                <input name="name_" required placeholder="round name" />
                <input name="date" type="date" required />
                <button>Add round</button>
              </form>
            </div>
          </li>
        ))}
      </ul>

      <h2>Applications per company</h2>
      {stats.map((s) => <div key={s.company}>{s.company}: {s.count}</div>)}
    </main>
  );
}
