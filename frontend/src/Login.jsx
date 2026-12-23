import { useState } from "react";
import { request } from "./api.js";

export default function Login({ onLogin }) {
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");

  async function send(path) {
    try {
      const { token } = await request(path, "POST", form);
      localStorage.setItem("token", token);
      onLogin();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <main>
      <h1>Job tracker</h1>
      <form onSubmit={(e) => { e.preventDefault(); send("login/"); }}>
        {["username", "password"].map((f) => (
          <input key={f} required type={f === "password" ? "password" : "text"} placeholder={f}
            aria-label={f} value={form[f]} onChange={(e) => setForm({ ...form, [f]: e.target.value })} />
        ))}
        <button>Log in</button>
        <button type="button" onClick={() => send("register/")}>Create account</button>
      </form>
      {error && <p role="alert">{error}</p>}
    </main>
  );
}
