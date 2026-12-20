"""
Flask backend for the Jarvis orb interface.

Run: python app.py
Open: http://127.0.0.1:5000
"""

import os
import threading

from flask import Flask, jsonify, render_template, request

import voice_assistant as va


app = Flask(__name__)
lock = threading.Lock()
replies: list[str] = []


def web_speak(text: str) -> None:
    """Replacement for va.speak: collect replies for the browser."""
    print(f"{va.ASSISTANT_NAME}: {text}")
    replies.append(text)


# handle_command() uses va.speak from the voice_assistant module.
va.speak = web_speak


def run_command(query: str) -> dict:
    replies.clear()
    keep_running = va.handle_command(query)
    return {"heard": query, "replies": list(replies), "quit": not keep_running}


@app.route("/")
def index():
    return render_template("index.html", name=va.ASSISTANT_NAME)


@app.post("/api/listen")
def api_listen():
    with lock:
        replies.clear()
        query = va.listen()
        if not query:
            return jsonify({"heard": "", "replies": list(replies), "quit": False})
        return jsonify(run_command(query))


@app.post("/api/command")
def api_command():
    text = (request.get_json(silent=True) or {}).get("text", "").strip().lower()
    if not text:
        return jsonify({"heard": "", "replies": [], "quit": False})
    with lock:
        return jsonify(run_command(text))


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=False,
        threaded=False,
    )
