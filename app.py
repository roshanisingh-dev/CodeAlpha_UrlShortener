import secrets
import sqlite3
import string
from urllib.parse import urlparse
from flask import Flask, jsonify, redirect, render_template_string, request

app = Flask(__name__)
DB_PATH = "urls.db"
ALPHABET = string.ascii_letters + string.digits

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>URL Shortener</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 540px; margin: 3rem auto; padding: 0 1rem; }
    form { display: flex; gap: 0.5rem; }
    input { flex: 1; padding: 0.6rem; font-size: 1rem; }
    button { padding: 0.6rem 1rem; font-size: 1rem; cursor: pointer; }
    .result { margin-top: 1.25rem; padding: 1rem; background: #f4f6f8; border-radius: 6px; }
    .error { color: #b91c1c; margin-top: 0.75rem; }
  </style>
</head>
<body>
  <h1>Simple URL Shortener</h1>
  <form id="shortenForm">
    <input type="url" id="urlInput" placeholder="https://example.com/very/long/url" required />
    <button type="submit">Shorten</button>
  </form>
  <div id="error" class="error"></div>
  <div id="result" class="result" style="display:none;"></div>

  <script>
    const form = document.getElementById("shortenForm");
    const input = document.getElementById("urlInput");
    const resultDiv = document.getElementById("result");
    const errorDiv = document.getElementById("error");

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      errorDiv.textContent = "";
      resultDiv.style.display = "none";

      const res = await fetch("/shorten", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: input.value })
      });
      const data = await res.json();

      if (!res.ok) {
        errorDiv.textContent = data.error || "Something went wrong";
        return;
      }

      resultDiv.style.display = "block";
      resultDiv.innerHTML = `
        <p><strong>Short URL:</strong> <a href="${data.short_url}" target="_blank">${data.short_url}</a></p>
        <p><strong>Stats:</strong> <a href="/stats/${data.short_code}" target="_blank">/stats/${data.short_code}</a></p>
      `;
    });
  </script>
</body>
</html>
"""


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                short_code TEXT UNIQUE NOT NULL,
                long_url TEXT NOT NULL,
                clicks INTEGER NOT NULL DEFAULT 0
            )
            """
        )


def is_valid_url(url: str) -> bool:
    parsed = urlparse(url.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def generate_code(length: int = 6) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


@app.get("/")
def home():
    return render_template_string(HTML_PAGE)


@app.post("/shorten")
def shorten_url():
    data = request.get_json(silent=True) or {}
    long_url = (data.get("url") or "").strip()

    if not is_valid_url(long_url):
        return jsonify({"error": "Provide a valid http or https URL"}), 400

    with get_db() as conn:
        existing = conn.execute(
            "SELECT short_code FROM urls WHERE long_url = ?", (long_url,)
        ).fetchone()
        if existing:
            code = existing["short_code"]
        else:
            for _ in range(10):
                code = generate_code()
                try:
                    conn.execute(
                        "INSERT INTO urls (short_code, long_url) VALUES (?, ?)",
                        (code, long_url),
                    )
                    conn.commit()
                    break
                except sqlite3.IntegrityError:
                    continue
            else:
                return jsonify({"error": "Could not generate unique code"}), 500

    short_url = request.host_url.rstrip("/") + "/" + code
    return jsonify({"short_code": code, "short_url": short_url, "long_url": long_url}), 201


@app.get("/<code>")
def redirect_to_url(code: str):
    with get_db() as conn:
        row = conn.execute(
            "SELECT long_url FROM urls WHERE short_code = ?", (code,)
        ).fetchone()
        if not row:
            return jsonify({"error": "Short URL not found"}), 404
        conn.execute(
            "UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (code,)
        )
        conn.commit()
    return redirect(row["long_url"], code=302)


@app.get("/stats/<code>")
def url_stats(code: str):
    with get_db() as conn:
        row = conn.execute(
            "SELECT short_code, long_url, clicks FROM urls WHERE short_code = ?",
            (code,),
        ).fetchone()
    if not row:
        return jsonify({"error": "Short URL not found"}), 404
    return jsonify(dict(row)), 200


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)