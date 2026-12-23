const BASE = (import.meta.env.VITE_API_URL || "http://localhost:8000") + "/api/";

export async function request(path, method = "GET", body) {
  const token = localStorage.getItem("token");
  const res = await fetch(BASE + path, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(token && { Authorization: `Token ${token}` }),
    },
    body: body && JSON.stringify(body),
  });
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (res.status === 401) {
    localStorage.removeItem("token");
    location.reload();
  }
  if (!res.ok) throw new Error(data.detail || JSON.stringify(data));
  return data;
}
