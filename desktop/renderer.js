
const messages = document.querySelector("#messages");
const promptInput = document.querySelector("#prompt");
const sendButton = document.querySelector("#send");
const micButton = document.querySelector("#mic");
const statusElement = document.querySelector("#status");
const voiceStatus = document.querySelector("#voiceStatus");
function setMicLabel(text) {
    const label = document.querySelector('#micButtonText');
    if (label) label.textContent = text.toUpperCase();
    else micButton.textContent = text;
}

const API_URL = "http://127.0.0.1:8010";
const VOICE_URL = "ws://127.0.0.1:8010/voice";

let voiceSocket = null;
let voiceActive = false;
let chatBusy = false;
let jarvisAwake = false;

let speechEnabled = localStorage.getItem("jarvis_nexus_speech") !== "false";
let currentUtterance = null;

// Speak a clean text response using the local system voice.
function speakReply(text) {
    if (!speechEnabled || !("speechSynthesis" in window)) {
        return;
    }

    if (typeof text !== "string" || !text.trim()) {
        return;
    }

    // Avoid reading long raw JSON or debug output aloud.
    const cleanText = text.trim();

    if (cleanText.startsWith("{") || cleanText.startsWith("[")) {
        return;
    }

    // Prevent overlapping responses.
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.lang = localStorage.getItem('jarvis_nexus_speech_locale') || 'en-IN';
    const personalities = {neutral:[1,1],warm:[.93,1.15],cinematic:[.84,.8],energetic:[1.13,1.2]};
    const personality = personalities[localStorage.getItem('jarvis_infinity_voice_style')] || personalities.neutral;
    utterance.rate = Math.min(1.5,Math.max(.7,personality[0]*Number(localStorage.getItem('jarvis_v7_voice_rate')||1)));
    utterance.pitch = Math.min(1.6,Math.max(.6,personality[1]*Number(localStorage.getItem('jarvis_v7_voice_pitch')||1)));
    utterance.volume = 1;

    utterance.onstart = () => {
        if (currentUtterance !== utterance) return;
        voiceStatus.textContent = "JARVIS is speaking...";
    };

    utterance.onend = () => {
        if (currentUtterance !== utterance) return;
        currentUtterance = null;

        if (voiceActive) {
            voiceStatus.textContent = jarvisAwake
                ? "JARVIS is awake — you can give another command."
                : "Listening for Hey JARVIS.";
        }
    };

    utterance.onerror = (event) => {
        if (currentUtterance !== utterance) return;
        currentUtterance = null;

        if (event.error !== "canceled" &&
            event.error !== "interrupted") {
            console.error("Speech error:", event.error);
            voiceStatus.textContent =
                "Speech error. Check Windows voice settings.";
        }
    };

    currentUtterance = utterance;
    const preferred = window.speechSynthesis.getVoices().find(v => v.lang.startsWith(utterance.lang.split('-')[0]));
    if (preferred) utterance.voice = preferred;
    window.speechSynthesis.speak(utterance);
}

function stopSpeaking() {
    if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
    }

    currentUtterance = null;
}


// Display a message in the chat
function addMessage(text, role) {
    const element = document.createElement("div");
    element.className = `msg ${role}`;
    element.textContent = text;
    document.querySelector("#chatEmpty")?.setAttribute("hidden", "");
    messages.appendChild(element);
    messages.scrollTop = messages.scrollHeight;
    return element;
}

// Check backend health
async function checkBackend() {
    try {
        const response = await fetch(`${API_URL}/health`);

        if (!response.ok) {
            throw new Error("Backend unavailable");
        }

        statusElement.textContent = "ONLINE";
        statusElement.classList.add("online");
    } catch {
        statusElement.textContent = "OFFLINE";
        statusElement.classList.remove("online");
    }
}

// Send text to the existing JARVIS chat endpoint
async function sendMessage(text = promptInput.value) {
    const message = text.trim();

    if (!message || chatBusy) return;

    chatBusy = true;
    sendButton.disabled = true;

    addMessage(message, "user");
    promptInput.value = "";

    const thinking = addMessage("Thinking...", "assistant");

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ message, language: localStorage.getItem('jarvis_nexus_language') || 'English' }),
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                typeof data.detail === "string"
                    ? data.detail
                    : JSON.stringify(data.detail || data)
            );
        }

        // Supports common response fields from the agent.
        const reply =
            data.response ??
            data.reply ??
            data.answer ??
            data.message ??
            "JARVIS returned a response without text.";

        const replyText =
    typeof reply === "string"
        ? reply
        : JSON.stringify(reply, null, 2);

thinking.textContent = replyText;
speakReply(replyText);

    } catch (error) {
        thinking.textContent = `Error: ${error.message}`;
    } finally {
        chatBusy = false;
        sendButton.disabled = false;
        promptInput.focus();
    }
}

// Start local Vosk microphone recognition
function startVoice() {
    if (voiceActive) return;

    voiceStatus.textContent = "Connecting to voice...";
    setMicLabel("Connecting...");

    try {
        const voiceParams = new URLSearchParams({language:localStorage.getItem('jarvis_nexus_language')||'English'});
        if (localStorage.getItem('jarvis_nexus_vosk_model')) voiceParams.set('model',localStorage.getItem('jarvis_nexus_vosk_model'));
        voiceSocket = new WebSocket(VOICE_URL + '?' + voiceParams.toString());

        voiceSocket.onopen = () => {
            voiceActive = true;
            voiceStatus.textContent = "Connected — initializing microphone...";
        };

        
voiceSocket.onmessage = (event) => {
    let data;

    try {
        data = JSON.parse(event.data);
    } catch {
        console.warn("Invalid voice message:", event.data);
        return;
    }

    if (data.status === "audio_level") {
        document.documentElement.style.setProperty('--audio-level', String(Math.max(.04, Math.min(1, Number(data.level)||0))));
        document.dispatchEvent(new CustomEvent('jarvis-audio-level', {detail:Number(data.level)||0}));
        return;
    }
    if (data.status === "speech_interrupt") {
        stopSpeaking();voiceStatus.textContent=data.message||'Speech interrupted.';return;
    }
    if (data.status === "listening") {
        jarvisAwake = Boolean(data.awake);
        voiceStatus.textContent = jarvisAwake
            ? "JARVIS is awake — give a command."
            : (data.message || "Listening for Hey JARVIS...");
        setMicLabel("Stop Listening");
        return;
    }

    if (data.status === "wake_detected") {
        jarvisAwake = true;
        voiceStatus.textContent =
            "JARVIS is awake — you can keep giving commands.";
        addMessage("Yes, I'm listening.", "assistant");
        speakReply("Yes, I'm listening.");
        return;
    }

    if (data.status === "sleeping") {
        jarvisAwake = false;
        stopSpeaking();
        voiceStatus.textContent =
            data.message || "JARVIS is sleeping. Say Hey JARVIS to wake me.";
        addMessage("Going to sleep. Say Hey JARVIS when you need me.", "assistant");
        return;
    }

    if (data.status === "command_received") {
        document.dispatchEvent(new CustomEvent('jarvis-voice-command',{detail:String(data.text||'')}));
        stopSpeaking(); // Barge-in: user speech interrupts current spoken reply.
        voiceStatus.textContent =
            `Processing command: ${data.text}`;
        addMessage(data.text, "user");
        return;
    }

    
if (data.status === "command_result") {
    const result = data.result;

    let reply = "I've finished processing your command.";

    if (result && typeof result === "object") {
        reply =
            result.response ??
            result.reply ??
            result.answer ??
            result.message ??
            result.detail ??
            "Command processed. Check the automation result for details.";
    } else if (typeof result === "string") {
        reply = result;
    }

    // Show the response in Electron.
    const replyText =
        typeof reply === "string"
            ? reply
            : JSON.stringify(reply, null, 2);

    addMessage(replyText, "assistant");

    // Speak the response aloud.
    speakReply(replyText);

    jarvisAwake = data.awake !== false;
    voiceStatus.textContent = jarvisAwake
        ? "Command completed — JARVIS is still listening."
        : "Listening for Hey JARVIS.";

    return;
}

    if (data.status === "error") {
        voiceStatus.textContent =
            `Voice error: ${data.message || "Unknown error"}`;

        addMessage(
            `JARVIS error: ${data.message || "Unknown error"}`,
            "assistant"
        );
        return;
    }

    console.log("Voice event:", data);
};


        voiceSocket.onerror = () => {
            voiceStatus.textContent =
                "Voice connection error. Check that the backend is running.";
        };

        voiceSocket.onclose = () => {
            voiceActive = false;
            jarvisAwake = false;
            voiceSocket = null;
            setMicLabel("Activate voice mode");

            if (!voiceStatus.textContent.startsWith("Voice error:")) {
                voiceStatus.textContent = "Voice disconnected";
            }
        };
    } catch (error) {
        voiceStatus.textContent = `Voice error: ${error.message}`;
        setMicLabel("Activate voice mode");
    }
}

// Stop voice recognition
function stopVoice() {
    if (voiceSocket) {
        voiceSocket.close();
    }

    voiceSocket = null;
    voiceActive = false;
    setMicLabel("Activate voice mode");
    voiceStatus.textContent = "Voice stopped";
}

// UI event handlers
sendButton.addEventListener("click", () => {
    sendMessage();
});

promptInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

micButton.addEventListener("click", () => {
    if (voiceActive || voiceSocket) {
        stopVoice();
    } else {
        startVoice();
    }
});

// Initialize
checkBackend();
setInterval(checkBackend, 10000);

/* JARVIS safe automation panel: rendered in the Automations view */
const automationPanel = document.createElement("section");


automationPanel.innerHTML = `
  <h3 style="margin:0">Desktop Automation</h3>
  <label for="ja-app">Approved application</label>
  <select id="ja-app">
    <option value="notepad">Notepad</option>
    <option value="calculator">Calculator</option>
    <option value="paint">Paint</option>
    <option value="file_explorer">File Explorer</option>
  </select>
  <button id="ja-open-app">Open application</button>

  <label for="ja-url">Website URL (http/https)</label>
  <input id="ja-url" placeholder="https://example.com" />
  <button id="ja-open-url">Open website</button>

  <label for="ja-search">Search file names</label>
  <input id="ja-search" placeholder="e.g. resume or notes" />
  <button id="ja-search-btn">Search Documents, Downloads and Desktop</button>

  <label for="ja-text">Text to type into the focused app</label>
  <textarea id="ja-text" rows="2" maxlength="1000"
    placeholder="Only type text you review first"></textarea>
  <button id="ja-type">Type text (requires confirmation)</button>

  <label for="ja-hotkey">PC control</label>
  <select id="ja-hotkey">
    <option value="volume_up">Increase volume</option>
    <option value="volume_down">Decrease volume</option>
    <option value="volume_mute">Mute / unmute</option>
    <option value="play_pause">Pause / resume media</option>
    <option value="switch_window">Switch active window</option>
    <option value="copy">Copy selection</option>
    <option value="paste">Paste clipboard</option>
    <option value="screenshot">Save screenshot to Pictures/JARVIS</option>
  </select>
  <button id="ja-control">Execute PC control (confirmation required)</button>

  <label for="ja-result">Automation result</label>
  <pre id="ja-result" style="white-space:pre-wrap;overflow-wrap:anywhere"></pre>
`;

document.querySelector("#automationMount").appendChild(automationPanel);

const speechControls = document.createElement("div");

speechControls.style.cssText = `
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 10px;
`;

speechControls.innerHTML = `
    <button id="ja-speech-toggle">Voice replies: ON</button>
    <button id="ja-stop-speaking">Stop speaking</button>
`;

automationPanel.appendChild(speechControls);

jaSpeechToggleSetup();

function jaSpeechToggleSetup() {
    const toggle = document.querySelector("#ja-speech-toggle");
    const stopButton = document.querySelector("#ja-stop-speaking");

    toggle.textContent = speechEnabled ? "Voice replies: ON" : "Voice replies: OFF";
    toggle.addEventListener("click", () => {
        speechEnabled = !speechEnabled;

        toggle.textContent = speechEnabled
            ? "Voice replies: ON"
            : "Voice replies: OFF";
        localStorage.setItem("jarvis_nexus_speech", String(speechEnabled));

        if (!speechEnabled) {
            stopSpeaking();
        }
    });

    stopButton.addEventListener("click", stopSpeaking);
}


const ja = (id) => document.querySelector(`#${id}`);
const jaResult = ja("ja-result");

async function automationRequest(path, body) {
  jaResult.textContent = "Working...";
  try {
    const response = await fetch(`${API_URL}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });

    const data = await response.json();
    jaResult.textContent = JSON.stringify(data, null, 2);

    if (!response.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : JSON.stringify(data.detail || data)
      );
    }
    return data;
  } catch (error) {
    jaResult.textContent = `Error: ${error.message}`;
    return null;
  }
}

ja("ja-open-app").addEventListener("click", async () => {
  const app = ja("ja-app").value;
  if (!confirm(`Allow JARVIS to open ${app}?`)) return;

  await automationRequest("/automation/execute", {
    action: "open_app",
    app,
    confirmed: true,
  });
});

ja("ja-open-url").addEventListener("click", async () => {
  const url = ja("ja-url").value.trim();
  if (!confirm(`Allow JARVIS to open this website?\n${url}`)) return;

  await automationRequest("/automation/execute", {
    action: "open_website",
    url,
    confirmed: true,
  });
});

ja("ja-search-btn").addEventListener("click", async () => {
  await automationRequest("/automation/search", {
    query: ja("ja-search").value.trim(),
    limit: 10,
  });
});

ja("ja-type").addEventListener("click", async () => {
  const text = ja("ja-text").value;
  if (!text) return;

  if (!confirm(
    "Switch to the application where you want the text typed, " +
    "then confirm. JARVIS will type into the currently focused window."
  )) return;

  // The user gets time to focus the intended window.
  jaResult.textContent = "Focus the intended application now. Typing in 3 seconds...";
  await new Promise((resolve) => setTimeout(resolve, 3000));

  await automationRequest("/automation/execute", {
    action: "workflow",
    confirmed: true,
    steps: [{ action: "type_text", text }],
  });
});


// -----------------------------
// Safe graphical memory manager
// -----------------------------
const memoryPanel = document.createElement("section");

memoryPanel.innerHTML = `
  <h3 style="margin:0">Memory Manager</h3>
  <small>Manage long-term saved memories. Conversation history is not changed here.</small>
  <div style="display:flex;gap:8px;flex-wrap:wrap">
    <input id="jm-search" placeholder="Search memories..." aria-label="Search memories" />
    <button id="jm-search-btn">Search</button>
    <button id="jm-refresh">Refresh</button>
  </div>
  <div id="jm-status" role="status" style="color:#9aafca">Loading memories...</div>
  <div id="jm-list" style="display:grid;gap:10px"></div>
`;
document.querySelector("#memoryMount").appendChild(memoryPanel);

const jm = (id) => memoryPanel.querySelector(`#${id}`);
const jmStatus = jm("jm-status");
const jmList = jm("jm-list");

async function memoryApi(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
  });
  const data = await response.json();
  if (!response.ok) {
    const detail = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail || data);
    throw new Error(detail);
  }
  return data;
}

function renderMemories(items) {
  jmList.replaceChildren();
  if (!items.length) {
    jmList.textContent = "No saved memories found.";
    return;
  }
  for (const item of items) {
    const card = document.createElement("article");
    card.style.cssText = "padding:12px;border:1px solid #344c6b;border-radius:10px;background:#091322;display:grid;gap:8px";
    const heading = document.createElement("strong");
    heading.textContent = `Memory #${item.id}`;
    const content = document.createElement("p");
    content.style.cssText = "margin:0;white-space:pre-wrap;overflow-wrap:anywhere";
    content.textContent = item.content;
    const date = document.createElement("small");
    date.textContent = `Updated: ${item.updated_at || "Unknown"}`;
    const controls = document.createElement("div");
    controls.style.cssText = "display:flex;gap:8px;flex-wrap:wrap";
    const edit = document.createElement("button");
    edit.textContent = "Edit";
    edit.addEventListener("click", async () => {
      const replacement = window.prompt(`Edit memory #${item.id}:`, item.content);
      if (replacement === null) return;
      if (!replacement.trim()) { alert("Memory cannot be empty."); return; }
      if (replacement.length > 1000) { alert("Memory must be 1000 characters or fewer."); return; }
      if (!window.confirm(`Save changes to memory #${item.id}?`)) return;
      try {
        jmStatus.textContent = "Updating memory...";
        const result = await memoryApi(`/memory/${item.id}`, {
          method: "PUT", body: JSON.stringify({ content: replacement, confirmed: true }),
        });
        jmStatus.textContent = result.message || "Memory updated.";
        await loadMemories();
      } catch (error) { jmStatus.textContent = `Error: ${error.message}`; }
    });
    const remove = document.createElement("button");
    remove.textContent = "Delete";
    remove.style.borderColor = "#b85b66";
    remove.addEventListener("click", async () => {
      if (!window.confirm(`Permanently delete memory #${item.id}? This cannot be undone.`)) return;
      try {
        jmStatus.textContent = "Deleting memory...";
        const result = await memoryApi(`/memory/${item.id}`, {
          method: "DELETE", body: JSON.stringify({ confirmed: true }),
        });
        jmStatus.textContent = result.message || "Memory deleted.";
        await loadMemories();
      } catch (error) { jmStatus.textContent = `Error: ${error.message}`; }
    });
    controls.append(edit, remove);
    card.append(heading, content, date, controls);
    jmList.appendChild(card);
  }
}

async function loadMemories(query = "") {
  jmStatus.textContent = "Loading memories...";
  try {
    const path = query.trim()
      ? `/memory/search?q=${encodeURIComponent(query.trim())}&limit=100`
      : "/memory?limit=100";
    const data = await memoryApi(path);
    renderMemories(data.memories || []);
    jmStatus.textContent = `${(data.memories || []).length} memory item(s) loaded.`;
  } catch (error) {
    jmStatus.textContent = `Could not load memories: ${error.message}`;
  }
}

jm("jm-refresh").addEventListener("click", () => { jm("jm-search").value = ""; loadMemories(); });
jm("jm-search-btn").addEventListener("click", () => loadMemories(jm("jm-search").value));
jm("jm-search").addEventListener("keydown", (event) => {
  if (event.key === "Enter") loadMemories(jm("jm-search").value);
});
loadMemories();

ja("ja-control").addEventListener("click", async () => {
  const key = ja("ja-hotkey").value;
  if (!confirm(`Allow JARVIS to perform PC action: ${key}?`)) return;
  const step = key === "screenshot" ? { action: "screenshot" } : { action: "hotkey", name: key };
  await automationRequest("/automation/execute", {action:"workflow", confirmed:true, steps:[step]});
});

// Stop this renderer's current voice and speech after the authenticated emergency action.
document.addEventListener('nexus-emergency-stop',()=>{stopVoice();stopSpeaking();});
