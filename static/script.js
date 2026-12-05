const messages = document.getElementById("messages");
const form = document.getElementById("form");
const input = document.getElementById("input");
const chips = document.getElementById("chips");
const clearBtn = document.getElementById("clear");

function addMessage(text, who, meta) {
  const div = document.createElement("div");
  div.className = "msg " + who;
  div.textContent = text;
  if (meta) {
    const m = document.createElement("span");
    m.className = "meta";
    m.textContent = meta;
    div.appendChild(m);
  }
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return div;
}

function showTyping() {
  const div = document.createElement("div");
  div.className = "msg bot typing";
  div.innerHTML = "<span></span><span></span><span></span>";
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return div;
}

function setChips(list) {
  chips.innerHTML = "";
  list.forEach(q => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "chip";
    b.textContent = q;
    b.onclick = () => send(q);
    chips.appendChild(b);
  });
}

async function send(text) {
  text = text.trim();
  if (!text) return;
  addMessage(text, "user");
  input.value = "";
  setChips([]);
  const typing = showTyping();
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text })
    });
    const data = await res.json();
    await new Promise(r => setTimeout(r, 400));
    typing.remove();
    const meta = data.type === "faq"
      ? `Matched: "${data.matched_question}" • ${Math.round(data.confidence * 100)}% match` : "";
    addMessage(data.answer, "bot", meta);
    if (data.suggestions && data.suggestions.length) setChips(data.suggestions);
  } catch (e) {
    typing.remove();
    addMessage("⚠️ Could not reach the server. Is app.py running?", "bot");
  }
}

async function start() {
  messages.innerHTML = "";
  addMessage("Hello! 👋 Ask me anything about orders, shipping, returns or payments.", "bot");
  try {
    const res = await fetch("/api/faqs");
    const data = await res.json();
    setChips(data.questions.slice(0, 5));
  } catch (e) {}
}

form.addEventListener("submit", e => { e.preventDefault(); send(input.value); });
clearBtn.addEventListener("click", start);
start();
