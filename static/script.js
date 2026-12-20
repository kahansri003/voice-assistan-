const orb = document.getElementById("orb");
const statusEl = document.getElementById("status");
const heardEl = document.getElementById("heard");
const replyEl = document.getElementById("reply");
const form = document.getElementById("typed");
const input = document.getElementById("text");

let busy = false;

const LABELS = {
  idle: "Press the orb and speak",
  listening: "Listening",
  thinking: "Thinking",
  speaking: "Speaking",
  off: "Goodbye",
};

function setState(state, label) {
  orb.dataset.state = state;
  statusEl.textContent = label || LABELS[state];
  orb.setAttribute("aria-label", state === "listening" ? "Listening" : "Start listening");
}

function say(text) {
  return new Promise((resolve) => {
    if (!("speechSynthesis" in window)) return resolve();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-IN";
    utterance.onend = resolve;
    utterance.onerror = resolve;
    window.speechSynthesis.speak(utterance);
  });
}

async function post(url, body) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {}),
  });
  if (!response.ok) throw new Error("Server error " + response.status);
  return response.json();
}

async function showResult(result) {
  heardEl.textContent = result.heard ? "\u201C" + result.heard + "\u201D" : "";

  if (result.replies.length === 0) {
    replyEl.textContent = result.heard ? "" : "Didn\u2019t catch that. Try again.";
    setState("idle");
    return;
  }

  setState("speaking");
  for (const line of result.replies) {
    replyEl.textContent = line;
    await say(line);
  }

  if (result.quit) {
    setState("off");
    orb.disabled = true;
  } else {
    setState("idle");
  }
}

async function run(request) {
  if (busy) return;
  busy = true;
  window.speechSynthesis && window.speechSynthesis.cancel();
  heardEl.textContent = "";
  replyEl.textContent = "";

  try {
    await showResult(await request());
  } catch (error) {
    setState("idle", "Can\u2019t reach the assistant");
    replyEl.textContent = "Check that app.py is still running in your terminal.";
  } finally {
    busy = false;
  }
}

function listenInBrowser() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    setState("idle", "Voice recognition is not supported in this browser");
    replyEl.textContent = "Use Chrome or Edge, or type your command below.";
    return;
  }

  const recognition = new SpeechRecognition();
  recognition.lang = "en-IN";
  recognition.interimResults = false;
  recognition.continuous = false;
  recognition.onresult = (event) => {
    const text = event.results[0][0].transcript;
    heardEl.textContent = "\u201C" + text + "\u201D";
    setState("thinking");
    run(() => post("/api/command", { text }));
  };
  recognition.onerror = (event) => {
    setState("idle", event.error === "not-allowed" ? "Microphone permission denied" : "Could not hear you");
  };
  recognition.onend = () => {
    if (orb.dataset.state === "listening") setState("idle");
  };
  recognition.start();
}

orb.addEventListener("click", () => {
  if (busy || orb.disabled) return;
  setState("listening");
  listenInBrowser();
});

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text || busy) return;
  input.value = "";
  setState("thinking");
  run(() => post("/api/command", { text }));
});
