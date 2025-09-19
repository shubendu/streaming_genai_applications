const output = document.getElementById("output");
const meta = document.getElementById("meta");

function reset() {
  output.innerText = "";
  meta.innerText = "";
}

async function sendHttp() {
  reset();
  const prompt = document.getElementById("prompt").value;

  const res = await fetch("/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt })
  });

  const data = await res.json();
  output.innerText = data.response;
  meta.innerText = JSON.stringify(data, null, 2);
}

async function sendHttpStream() {
  reset();
  const prompt = document.getElementById("prompt").value;

  const res = await fetch("/chat/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt })
  });

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let text = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    const chunk = decoder.decode(value);
    text += chunk;
    output.innerText = text;
  }
}

function sendWS() {
  reset();
  const prompt = document.getElementById("prompt").value;
  const socket = new WebSocket(`ws://${window.location.host}/ws/chat`);

  socket.onopen = () => {
    socket.send(prompt);
  };

  socket.onmessage = (event) => {
    try {
      const json = JSON.parse(event.data);
      if (json.type === "meta") {
        meta.innerText = JSON.stringify(json, null, 2);
      } else if (json.error) {
        output.innerText += `[ERROR]: ${json.error}`;
      }
    } catch {
      output.innerText += event.data;
    }
  };

  socket.onerror = (err) => {
    output.innerText += "\n[WebSocket error]";
  };
}
