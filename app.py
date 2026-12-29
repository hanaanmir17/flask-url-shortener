"""A minimal URL shortener built with Flask (in-memory storage)."""
import string
import random
from urllib.parse import urlsplit

from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)
url_map = {}

PAGE = """
<!doctype html>
<title>URL Shortener</title>
<h1>URL Shortener</h1>
<form method="post">
  <input type="url" name="url" placeholder="https://example.com" required style="width:300px">
  <button type="submit">Shorten</button>
</form>
{% if error %}
  <p>{{ error }}</p>
{% endif %}
{% if short_url %}
  <p>Short URL: <a href="{{ short_url }}">{{ short_url }}</a></p>
{% endif %}
<ul>
{% for code, target in urls.items() %}
  <li>/{{ code }} -> {{ target }}</li>
{% endfor %}
</ul>
"""


def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    while True:
        code = "".join(random.choice(chars) for _ in range(length))
        if code not in url_map:
            return code


def is_web_url(url):
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.netloc)


@app.route("/", methods=["GET", "POST"])
def index():
    short_url = None
    if request.method == "POST":
        target = request.form.get("url", "").strip()
        if not is_web_url(target):
            error = "Enter a full URL starting with http:// or https://"
            return render_template_string(PAGE, error=error, urls=url_map), 400
        code = generate_code()
        url_map[code] = target
        short_url = request.host_url + code
    return render_template_string(PAGE, short_url=short_url, urls=url_map)


@app.route("/<code>")
def go_to(code):
    target = url_map.get(code)
    if target is None:
        return "Not found", 404
    return redirect(target)


if __name__ == "__main__":
    app.run(debug=True)
