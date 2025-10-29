const API_BASE = window.API_BASE || ""; // same origin when hosted under FastAPI /ui

const chatEl = document.getElementById("chat");
const statusEl = document.getElementById("status");
const formEl = document.getElementById("chatForm");
const promptEl = document.getElementById("prompt");
const newChatBtn = document.getElementById("newChatBtn");
const loaderEl = document.getElementById("loader");
const themeToggleBtn = document.getElementById("themeToggle");
 

async function checkHealth() {
  try {
    await fetch(`${API_BASE}/health`);
    statusEl.textContent = ""; // hide status text per request
  } catch (e) {
    statusEl.textContent = "";
  }
}

function appendMessage(role, content) {
  const row = document.createElement("div");
  row.className = `msg ${role}`;
  const roleEl = document.createElement("div");
  roleEl.className = "role";
  roleEl.textContent = role;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  if (role === "assistant" && window.marked) {
    bubble.innerHTML = window.marked.parse(content || "");
  } else {
    bubble.textContent = content;
  }
  row.appendChild(roleEl);
  row.appendChild(bubble);
  chatEl.appendChild(row);
  chatEl.scrollTop = chatEl.scrollHeight;
}

async function sendChat(prompt) {
  const body = {
    prompt,
    system_prompt: null,
    model: "gemini-2.5-flash"
  };
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `HTTP ${res.status}`);
  }
  const data = await res.json();
  return data.text;
}

 

formEl.addEventListener("submit", async (e) => {
  e.preventDefault();
  const value = promptEl.value.trim();
  if (!value) return;
  appendMessage("user", value);
  promptEl.value = "";
  formEl.querySelector("button").disabled = true;
  loaderEl.classList.remove("hidden");
  try {
    const reply = await sendChat(value);
    appendMessage("assistant", reply || "(no response)");
  } catch (err) {
    appendMessage("assistant", `Error: ${err.message}`);
  } finally {
    formEl.querySelector("button").disabled = false;
    loaderEl.classList.add("hidden");
  }
});

 

newChatBtn.addEventListener("click", async (e) => {
  e.preventDefault();
  newChatBtn.disabled = true;
  try {
    await fetch(`${API_BASE}/memory/reset`, { method: "POST" });
    chatEl.innerHTML = "";
  } finally {
    newChatBtn.disabled = false;
  }
});

// Theme toggle
themeToggleBtn.addEventListener("click", () => {
  const root = document.documentElement;
  root.classList.toggle("light");
});

checkHealth();


