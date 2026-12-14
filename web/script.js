const chatArea = document.getElementById("chatArea");
const welcomeState = document.getElementById("welcomeState");
const messagesEl = document.getElementById("messages");
const chatForm = document.getElementById("chatForm");
const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");
const gearBtn = document.getElementById("gearBtn");
const settingsPanel = document.getElementById("settingsPanel");
const topKRange = document.getElementById("topKRange");
const topKVal = document.getElementById("topKVal");
const thresholdRange = document.getElementById("thresholdRange");
const thresholdVal = document.getElementById("thresholdVal");
const healthMeta = document.getElementById("healthMeta");

let isStreaming = false;

function escapeHtml(text) {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function renderSafeMarkdown(raw) {
  const escaped = escapeHtml(raw);
  const lines = escaped.split(/\r?\n/);
  const htmlParts = [];
  let inList = false;

  for (const line of lines) {
    const formatted = line.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    if (formatted.startsWith("- ")) {
      if (!inList) {
        htmlParts.push("<ul>");
        inList = true;
      }
      htmlParts.push(`<li>${formatted.slice(2)}</li>`);
    } else {
      if (inList) {
        htmlParts.push("</ul>");
        inList = false;
      }
      if (formatted.trim() === "") {
        htmlParts.push("<br>");
      } else {
        htmlParts.push(`<p style="margin: 0 0 6px;">${formatted}</p>`);
      }
    }
  }
  if (inList) {
    htmlParts.push("</ul>");
  }
  return htmlParts.join("");
}

function scrollToBottom() {
  chatArea.scrollTop = chatArea.scrollHeight;
}

function appendUserMessage(text) {
  welcomeState.classList.add("hidden");
  const row = document.createElement("div");
  row.className = "user-row";
  const bubble = document.createElement("div");
  bubble.className = "user-bubble";
  bubble.textContent = text;
  row.appendChild(bubble);
  messagesEl.appendChild(row);
  scrollToBottom();
}

function createAssistantMessage() {
  const row = document.createElement("div");
  row.className = "assistant-row";

  const avatar = document.createElement("div");
  avatar.className = "assistant-avatar";
  avatar.textContent = "🔮";

  const body = document.createElement("div");
  body.className = "assistant-body";

  const textEl = document.createElement("div");
  textEl.className = "assistant-text";
  textEl.innerHTML = '<div class="typing-dots" aria-label="Thinking"><span></span><span></span><span></span></div>';

  body.appendChild(textEl);
  row.appendChild(avatar);
  row.appendChild(body);
  messagesEl.appendChild(row);
  scrollToBottom();

  return { body, textEl };
}

function appendSources(bodyEl, sources) {
  if (!sources || sources.length === 0) return;

  const details = document.createElement("details");
  details.className = "sources-details";

  const summary = document.createElement("summary");
  summary.textContent = `Sources (${sources.length})`;
  details.appendChild(summary);

  for (const s of sources) {
    const item = document.createElement("div");
    item.className = "source-item";

    const meta = document.createElement("div");
    meta.className = "source-meta";
    meta.textContent = `Record ${s.id} · similarity ${Number(s.score).toFixed(2)} · ${s.category}`;

    const qa = document.createElement("div");
    qa.innerHTML = `<strong>Q:</strong> ${escapeHtml(s.question)}<br><strong>A:</strong> ${escapeHtml(s.answer)}`;

    item.appendChild(meta);
    item.appendChild(qa);
    details.appendChild(item);
  }

  bodyEl.appendChild(details);
}

async function sendQuestion(rawQuestion) {
  const question = rawQuestion.trim();
  if (!question || isStreaming) return;

  isStreaming = true;
  sendBtn.disabled = true;
  questionInput.value = "";
  questionInput.style.height = "auto";

  appendUserMessage(question);
  const { body, textEl } = createAssistantMessage();

  let sources = [];
  let answerText = "";
  let gotError = false;

  try {
    const res = await fetch("/api/chat/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        top_k: Number(topKRange.value),
        threshold: Number(thresholdRange.value),
      }),
    });

    if (!res.ok) {
      let detail = `Request failed (${res.status})`;
      try {
        const errJson = await res.json();
        if (errJson.detail) {
          detail = typeof errJson.detail === "string" ? errJson.detail : JSON.stringify(errJson.detail);
        }
      } catch (_) {}
      throw new Error(detail);
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });

      const frames = buffer.split("\n\n");
      buffer = frames.pop() || "";

      for (const frame of frames) {
        let eventName = "message";
        let dataLine = "";
        for (const line of frame.split("\n")) {
          if (line.startsWith("event:")) {
            eventName = line.slice(6).trim();
          } else if (line.startsWith("data:")) {
            dataLine += line.slice(5).trim();
          }
        }
        if (!dataLine) continue;
        const payload = JSON.parse(dataLine);

        if (eventName === "sources") {
          sources = payload.sources || [];
        } else if (eventName === "token") {
          answerText += payload.text || "";
          textEl.innerHTML = renderSafeMarkdown(answerText);
          scrollToBottom();
        } else if (eventName === "error") {
          gotError = true;
          throw new Error(payload.detail || "Streaming failed.");
        } else if (eventName === "done") {
          if (payload.grounded && sources.length > 0) {
            appendSources(body, sources);
          }
          scrollToBottom();
        }
      }
    }
  } catch (err) {
    if (!gotError || !answerText) {
      textEl.innerHTML = `<div class="error-text">${escapeHtml(err.message || "Could not reach the server.")}</div>`;
    }
  } finally {
    isStreaming = false;
    sendBtn.disabled = false;
    questionInput.focus();
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  sendQuestion(questionInput.value);
});

questionInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendQuestion(questionInput.value);
  }
});

questionInput.addEventListener("input", () => {
  questionInput.style.height = "auto";
  questionInput.style.height = `${Math.min(questionInput.scrollHeight, 130)}px`;
});

document.querySelectorAll(".suggestion-card").forEach((btn) => {
  btn.addEventListener("click", () => {
    sendQuestion(btn.dataset.question || "");
  });
});

clearBtn.addEventListener("click", () => {
  if (isStreaming) return;
  messagesEl.innerHTML = "";
  welcomeState.classList.remove("hidden");
  questionInput.focus();
});

gearBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  const isHidden = settingsPanel.classList.toggle("hidden");
  gearBtn.setAttribute("aria-expanded", String(!isHidden));
});

document.addEventListener("click", (e) => {
  if (!settingsPanel.contains(e.target) && e.target !== gearBtn) {
    settingsPanel.classList.add("hidden");
    gearBtn.setAttribute("aria-expanded", "false");
  }
});

topKRange.addEventListener("input", () => {
  topKVal.textContent = topKRange.value;
});

thresholdRange.addEventListener("input", () => {
  thresholdVal.textContent = Number(thresholdRange.value).toFixed(2);
});

async function loadHealth() {
  try {
    const res = await fetch("/api/health");
    if (!res.ok) throw new Error("Health check failed");
    const data = await res.json();
    healthMeta.textContent = `${data.records} FAQ records · ${data.model}`;
  } catch (_) {
    healthMeta.textContent = "Server status unavailable";
  }
}

loadHealth();
