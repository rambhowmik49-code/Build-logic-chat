from flask import Flask, request, render_template_string, jsonify

app = Flask(__name__)
queues = {"Online": [], "Online1": []}

CHAR_MAP = {
    " ": 0,
    **{chr(97 + i): i + 1 for i in range(26)},
    **{chr(65 + i): 64 + i + 1 for i in range(26)},
    **{str(i): 27 + i for i in range(10)},
    ".": 37, ",": 38, "!": 39, "?": 40, "/": 41, '"': 42,
    "-": 43, ":": 44, "(": 45, ")": 46
}

HTML = """<!DOCTYPE html>
<html>
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Build Logic! HTTP Chat</title>
  <style>
    * { box-sizing: border-box; font-family: monospace; }
    body { margin: 0; background: #0d1117; color: #e6edf3; padding: 16px; display: flex; justify-content: center; }
    .card { width: 100%; max-width: 440px; background: #161b22; border: 1px solid #30363d; border-radius: 12px; padding: 20px; }
    h2 { margin: 0 0 6px; color: #58a6ff; }
    p { margin: 0 0 16px; font-size: 13px; color: #8b949e; }
    .row { display: flex; gap: 6px; margin-bottom: 14px; }
    input, textarea { width: 100%; background: #0d1117; border: 1px solid #30363d; border-radius: 8px; padding: 12px; color: #fff; font-size: 16px; }
    .pill { background: #21262d; border: 1px solid #30363d; color: #c9d1d9; border-radius: 8px; padding: 0 12px; }
    .preview { background: #010409; border: 1px solid #30363d; border-radius: 8px; padding: 10px; margin: 12px 0; min-height: 64px; color: #3fb950; white-space: pre-wrap; word-break: break-all; }
    .btns { display: flex; gap: 8px; }
    .send { flex: 1; background: #238636; border: none; color: #fff; padding: 14px; border-radius: 8px; font-weight: bold; font-size: 16px; }
    .clear { background: #21262d; border: 1px solid #f85149; color: #f85149; padding: 14px; border-radius: 8px; }
    #status { margin-top: 12px; font-size: 14px; color: #58a6ff; }
  </style>
</head>
<body>
  <div class="card">
    <h2>Build Logic! HTTP Chat</h2>
    <p>Send live text to the in-game Text Panel board.</p>
    <div class="row">
      <input id="sid" value="Online" placeholder="Room ID">
      <button class="pill" onclick="sid.value='Online'">Online</button>
      <button class="pill" onclick="sid.value='Online1'">Online1</button>
    </div>
    <textarea id="msg" rows="3" maxlength="200" placeholder="Type message..." oninput="upd()"></textarea>
    <div id="prev" class="preview">Waiting for text...</div>
    <div class="btns">
      <button class="send" onclick="send()">Send to Board</button>
      <button class="clear" onclick="clr()">Clear</button>
    </div>
    <div id="status"></div>
  </div>
  <script>
    function upd() {
      const v = msg.value;
      prev.textContent = v ? (v.match(/.{1,28}/g) || []).join('\\n') : 'Waiting for text...';
    }
    async function send() {
      if (!sid.value || !msg.value) return;
      status.textContent = 'Sending...';
      const r = await fetch('/api/send', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({sid: sid.value.trim(), msg: msg.value})
      });
      const d = await r.json();
      status.textContent = d.ok ? `Sent ${d.queued} chars to "${d.sid}"!` : d.error;
      if (d.ok) { msg.value = ''; upd(); }
    }
    async function clr() {
      await fetch('/api/clear', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({sid: sid.value.trim()})
      });
      status.textContent = `Cleared "${sid.value.trim()}".`;
    }
  </script>
</body>
</html>"""

@app.route("/")
@app.route("/edit")
@app.route("/typewriter/edit")
def home():
    return render_template_string(HTML)

@app.route("/api/send", methods=["POST"])
def send():
    d = request.get_json(silent=True) or {}
    sid, msg = str(d.get("sid", "Online")).strip(), str(d.get("msg", ""))[:200]
    if not sid or not msg:
        return jsonify({"ok": False, "error": "Enter room and message."}), 400
    queues.setdefault(sid, []).extend(list(msg))
    return jsonify({"ok": True, "sid": sid, "queued": len(msg)})

@app.route("/api/clear", methods=["POST"])
def clear():
    d = request.get_json(silent=True) or {}
    queues[str(d.get("sid", "Online")).strip()] = []
    return jsonify({"ok": True})

@app.route("/poll", methods=["POST"])
def poll():
    d = request.get_json(silent=True) or {}
    sid = str(d.get("value", "Online")).strip()
    if queues.get(sid):
        return str(CHAR_MAP.get(queues[sid].pop(0), 0))
    return "0"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

