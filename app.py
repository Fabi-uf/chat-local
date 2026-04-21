from flask import Flask, request, jsonify, render_template_string
from datetime import datetime

app = Flask(__name__)

USERS = {
    "fabi": {
        "password": "1234",
        "photo": "static/images.jpeg"
    },
    "ana": {
        "password": "1234",
        "photo": "static/michivaca.jpeg"
    }
}

MESSAGES = []

HTML = '''
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Chat local privado</title>
  <style>
    * { box-sizing: border-box; }

    body {
      margin: 0;
      font-family: Arial, sans-serif;
      background: #0f172a;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }

    .container {
      width: 100%;
      max-width: 900px;
      background: #1e293b;
      border-radius: 18px;
      box-shadow: 0 10px 30px rgba(0,0,0,0.6);
      overflow: hidden;
    }

    .header {
      background: #020617;
      color: #38bdf8;
      padding: 18px 22px;
      font-size: 22px;
      font-weight: bold;
    }

    .login, .chat {
      padding: 20px;
      color: #e2e8f0;
    }

    .login-box {
      max-width: 380px;
      margin: 20px auto;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    input {
      padding: 12px;
      border: 1px solid #334155;
      border-radius: 10px;
      font-size: 15px;
      background: #0f172a;
      color: #e2e8f0;
    }

    button {
      padding: 12px;
      border: none;
      border-radius: 10px;
      background: #38bdf8;
      color: black;
      font-size: 15px;
      cursor: pointer;
      font-weight: bold;
    }

    button:hover {
      background: #0ea5e9;
    }

    .hidden {
      display: none;
    }

    #messages {
      height: 420px;
      overflow-y: auto;
      border: 1px solid #334155;
      border-radius: 12px;
      padding: 15px;
      background: #020617;
      margin-bottom: 15px;
    }

    .msg {
      margin-bottom: 12px;
      padding: 10px 12px;
      border-radius: 12px;
      max-width: 85%;
      word-wrap: break-word;
    }

    .mine {
      background: #0ea5e9;
      color: black;
      margin-left: auto;
      text-align: right;
    }

    .other {
      background: #334155;
      color: #e2e8f0;
      margin-right: auto;
    }

    .meta {
      font-size: 12px;
      opacity: 0.7;
      margin-top: 5px;
    }

    .send-row {
      display: flex;
      gap: 10px;
    }

    .send-row input {
      flex: 1;
    }

    .status {
      margin-bottom: 10px;
      color: #94a3b8;
      font-size: 14px;
    }

    .error {
      color: #f87171;
      font-size: 14px;
    }

    .message-row {
      display: flex;
      gap: 10px;
      align-items: flex-start;
    }

    .avatar {
      width: 35px;
      height: 35px;
      border-radius: 50%;
      object-fit: cover;
      border: 2px solid rgba(255,255,255,0.2);
      flex-shrink: 0;
    }

    .bubble-content {
      max-width: 100%;
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">Chat local privado</div>

    <div class="login" id="loginView">
      <div class="login-box">
        <input type="text" id="username" placeholder="Usuario">
        <input type="password" id="password" placeholder="Contraseña">
        <button onclick="login()">Entrar</button>
        <div class="error" id="loginError"></div>
      </div>
    </div>

    <div class="chat hidden" id="chatView">
      <div class="status" id="statusText"></div>
      <div id="messages"></div>
      <div class="send-row">
        <input type="text" id="messageInput" placeholder="Escribe un mensaje..." onkeydown="if(event.key==='Enter') sendMessage()">
        <button onclick="sendMessage()">Enviar</button>
      </div>
    </div>
  </div>

  <script>
    let currentUser = localStorage.getItem('chat_user') || '';
    let currentPassword = localStorage.getItem('chat_pass') || '';
    let intervalId = null;
    let lastMessageCount = 0;

    if ("Notification" in window && Notification.permission !== "granted") {
      Notification.requestPermission();
    }

    async function login() {
      const username = document.getElementById('username').value.trim();
      const password = document.getElementById('password').value.trim();
      const error = document.getElementById('loginError');
      error.textContent = '';

      const res = await fetch('/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });

      const data = await res.json();

      if (data.ok) {
        currentUser = username;
        currentPassword = password;
        localStorage.setItem('chat_user', username);
        localStorage.setItem('chat_pass', password);
        showChat();
      } else {
        error.textContent = data.error || 'No se pudo iniciar sesión';
      }
    }

    async function showChat() {
      document.getElementById('loginView').classList.add('hidden');
      document.getElementById('chatView').classList.remove('hidden');
      document.getElementById('statusText').textContent = 'Conectada como: ' + currentUser;

      const res = await fetch('/messages');
      const data = await res.json();
      lastMessageCount = data.length;

      loadMessages();

      if (intervalId) clearInterval(intervalId);
      intervalId = setInterval(loadMessages, 1500);
    }

    async function loadMessages() {
      if (!currentUser) return;

      const res = await fetch('/messages');
      const data = await res.json();
      const box = document.getElementById('messages');

      if (data.length > lastMessageCount) {
        const newMsg = data[data.length - 1];

        if (newMsg.user !== currentUser) {
          try {
            const audio = new Audio("https://www.soundjay.com/buttons/sounds/button-3.mp3");
            audio.play();
          } catch (e) {
            console.log("No se pudo reproducir sonido");
          }

          if ("Notification" in window && Notification.permission === "granted") {
            new Notification("Nuevo mensaje 💬", {
              body: newMsg.user + ": " + newMsg.text,
              icon: newMsg.photo
            });
          }
        }
      }

      lastMessageCount = data.length;
      box.innerHTML = '';

      data.forEach(msg => {
        const div = document.createElement('div');
        div.className = 'msg ' + (msg.user === currentUser ? 'mine' : 'other');

        div.innerHTML = `
          <div class="message-row" style="justify-content:${msg.user === currentUser ? 'flex-end' : 'flex-start'};">
            ${msg.user !== currentUser ? `<img src="${msg.photo}" class="avatar">` : ''}
            <div class="bubble-content">
              <div>${escapeHtml(msg.text)}</div>
              <div class="meta">${escapeHtml(msg.user)} · ${escapeHtml(msg.time)}</div>
            </div>
            ${msg.user === currentUser ? `<img src="${msg.photo}" class="avatar">` : ''}
          </div>
        `;

        box.appendChild(div);
      });

      box.scrollTop = box.scrollHeight;
    }

    async function sendMessage() {
      const input = document.getElementById('messageInput');
      const text = input.value.trim();

      if (!text) return;

      const res = await fetch('/send', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: currentUser,
          password: currentPassword,
          text: text
        })
      });

      const data = await res.json();

      if (data.ok) {
        input.value = '';
        loadMessages();
      } else {
        alert(data.error || 'Error al enviar');
      }
    }

    function escapeHtml(text) {
      const div = document.createElement('div');
      div.innerText = text;
      return div.innerHTML;
    }

    window.onload = async () => {
      if (currentUser && currentPassword) {
        const res = await fetch('/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ username: currentUser, password: currentPassword })
        });

        const data = await res.json();

        if (data.ok) {
          showChat();
          return;
        }
      }

      document.getElementById('username').value = currentUser;
      document.getElementById('password').value = currentPassword;
    }
  </script>
</body>
</html>
'''

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json(force=True)
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()

    if username in USERS and USERS[username]["password"] == password:
        return jsonify({"ok": True})

    return jsonify({"ok": False, "error": "Usuario o contraseña incorrectos"}), 401

@app.route('/messages', methods=['GET'])
def messages():
    return jsonify(MESSAGES)

@app.route('/send', methods=['POST'])
def send():
    data = request.get_json(force=True)
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()
    text = (data.get('text') or '').strip()

    if username not in USERS or USERS[username]["password"] != password:
        return jsonify({"ok": False, "error": "No autorizado"}), 401

    if not text:
        return jsonify({"ok": False, "error": "Mensaje vacío"}), 400

    MESSAGES.append({
        "user": username,
        "text": text,
        "time": datetime.now().strftime('%H:%M:%S'),
        "photo": USERS[username]["photo"]
    })

    return jsonify({"ok": True})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
  

  