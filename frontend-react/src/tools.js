const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function callTool(endpoint, body) {
  const token = localStorage.getItem("nova_token");

  const response = await fetch(`${BASE}/tools/${endpoint}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(body),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Nova AI tool failed.");
  }

  return data;
}

const tools = {
  search: (query) =>
    callTool("search", { query }),

  summarize: (url) =>
    callTool("summarize", { url }),

  images: (query) =>
    callTool("images", { query }),

  weather: (location) =>
    callTool("weather", { location }),

  currency: (base = "USD", target = "INR") =>
    callTool("currency", { base, target }),
};

export default tools;