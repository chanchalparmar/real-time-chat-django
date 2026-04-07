const usernameInput = document.getElementById("usernameInput");
const roomInput = document.getElementById("roomInput");
const connectBtn = document.getElementById("connectBtn");
const messagesEl = document.getElementById("messages");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const connectionState = document.getElementById("connectionState");
const userCount = document.getElementById("userCount");
const typingIndicator = document.getElementById("typingIndicator");

let socket = null;
let typingTimeout = null;

function getUsername() {
  const name = usernameInput.value.trim();
  return name || "Anonymous";
}

function normalizeRoomName(value) {
  const room = value.trim().toLowerCase();
  return (room || "general").replace(/[^\w]/g, "");
}

function formatTime(isoString) {
  return new Date(isoString).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function setConnectionStatus(text, isConnected) {
  connectionState.textContent = text;
  connectionState.style.color = isConnected ? "#57d38c" : "#ff8c8c";
}

function appendMessage({ username, message, timestamp }) {
  const currentUser = getUsername();
  const typeClass = username === currentUser ? "me" : "other";
  const wrapper = document.createElement("article");
  wrapper.className = `message ${typeClass}`;

  wrapper.innerHTML = `
    <div class="meta">
      <strong>${username}</strong>
      <span>${formatTime(timestamp)}</span>
    </div>
    <p class="content"></p>
  `;
  wrapper.querySelector(".content").textContent = message;

  messagesEl.appendChild(wrapper);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function sendTyping(isTyping) {
  if (!socket || socket.readyState !== WebSocket.OPEN) return;
  socket.send(
    JSON.stringify({
      type: "typing",
      username: getUsername(),
      is_typing: isTyping,
    })
  );
}

function connectWebSocket() {
  const room = normalizeRoomName(roomInput.value);
  roomInput.value = room;

  if (socket) {
    socket.close();
  }

  const wsUrl = `ws://127.0.0.1:8000/ws/chat/${room}/`;
  socket = new WebSocket(wsUrl);

  socket.onopen = () => {
    setConnectionStatus(`Connected to room: ${room}`, true);
    typingIndicator.textContent = "";
  };

  socket.onmessage = (event) => {
    const payload = JSON.parse(event.data);

    if (payload.type === "message") {
      appendMessage(payload);
      return;
    }

    if (payload.type === "user_count") {
      userCount.textContent = `Users online: ${payload.count}`;
      return;
    }

    if (payload.type === "typing") {
      if (payload.username === getUsername()) return;
      typingIndicator.textContent = payload.is_typing
        ? `${payload.username} is typing...`
        : "";
      return;
    }

    if (payload.type === "error") {
      alert(payload.message);
    }
  };

  socket.onclose = () => {
    setConnectionStatus("Disconnected", false);
    userCount.textContent = "Users online: 0";
    typingIndicator.textContent = "";
  };
}

connectBtn.addEventListener("click", connectWebSocket);

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!socket || socket.readyState !== WebSocket.OPEN) {
    alert("Connect to a room first.");
    return;
  }

  const text = messageInput.value.trim();
  if (!text) return;

  socket.send(
    JSON.stringify({
      username: getUsername(),
      message: text,
    })
  );

  messageInput.value = "";
  sendTyping(false);
});

messageInput.addEventListener("input", () => {
  if (!socket || socket.readyState !== WebSocket.OPEN) return;
  sendTyping(true);
  clearTimeout(typingTimeout);
  typingTimeout = setTimeout(() => sendTyping(false), 800);
});

// Connect to the default room automatically on page load.
connectWebSocket();
