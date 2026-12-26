#!/usr/bin/env python3

import os
import re
import shutil
import stat
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

import logo

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
PUBLIC = ROOT / "public"

# Page organisation for POC. Reference is a single multilingual sample.
PAGES = (
    ("/", "index.txt", "en", "Home"),
    ("/reference/", "reference.txt", "en", "Reference"),
    ("/en/architecture/", "architecture/en.txt", "en", "Architecture EN"),
    ("/fr/architecture/", "architecture/fr.txt", "fr", "Architecture FR"),
)


def site_url():
    # Cloudflare handles the separation between staging and production.
    origin = os.environ.get("PUBLIC_SITE_URL", "http://127.0.0.1:8000").rstrip("/")
    if not re.fullmatch(r"https?://[a-zA-Z0-9.-]+(?::[0-9]+)?", origin):
        raise ValueError("PUBLIC_SITE_URL must be an HTTP(S) origin")
    return origin


def render_blocks(body, path):
    blocks = []
    for block in body.rstrip("\n").split("\n\n"):
        if not block:
            continue
        lines = block.split("\n")
        if re.fullmatch(r"[-=]{3,}", lines[-1]):
            rule = lines.pop()
            if lines:
                level = 1 if rule.startswith("=") else 2
                blocks.append(f"<h{level}>{' '.join(lines)}</h{level}>")
            blocks.append(f'<div class="rule" aria-hidden="true">{rule}</div>')
        elif path == "/" or (path == "/404" and block.startswith("STR4T0TT0")):
            blocks.append(f'<div class="intro">{block}</div>')
        elif (block.startswith(("<span", "$ curl ", "    "))
              or re.search(r"[─│┌└]|^\d{40,}$", block)
              or (len(lines) > 1 and re.search(r" {2,}", block))):
            focus = ' tabindex="0"' if max(map(len, lines)) > 28 else ""
            blocks.append(f'<pre{focus}>{block}</pre>')
        else:
            if lines[0] in ("Context", "Decision", "Consequences",
                             "Contexte", "Décision", "Conséquences"):
                blocks.append(f"<h3>{lines.pop(0)}</h3>")
            blocks.append(f"<p>{' '.join(lines)}</p>")
    return "\n".join(blocks)


def render_html(text, lang, title, path):
    wordmark = ""
    if path == "/":
        # Only the Unicode logo needs tightly stacked rows.
        wordmark, text = logo.render_web(text)

    body = escape(text, quote=False)
    if path == "/":
        # Homepage already lists its links in CONTENTS.
        nav = ""
        intro, heading, contents = body.partition("\nCONTENTS\n")
        for url, _, language, _ in PAGES:
            if url != "/":
                link = f'<a href="{url}" hreflang="{language}">{url}</a>'
                contents = contents.replace(f"    {url}\n", f"    {link}\n")
        body = intro + heading + contents
    else:
        links = " ".join(
            f'<a href="{url}" hreflang="{language}">{escape(label)}</a>'
            for url, _, language, label in PAGES
        )
        nav = f"<nav>{links}</nav>"

    if path == "/404":
        # Dynamic link to the current host.
        home = site_url() + "/"
        body = body.replace(f"$ curl {home}", f'$ curl <a href="/">{home}</a>')

        # Avoid white line on the 404 illustration.
        body = re.sub(r"(?m)^[█ ][█ \n]*█$",
                      r'<span class="logo" role="img" aria-label="404">\g<0></span>',
                      body, count=1)

    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} | STR4T0TT0</title>
  <link rel="stylesheet" href="/assets/style.css">
</head>
<body>
  {nav}
  <main>{wordmark}{render_blocks(body, path)}</main>
</body>
</html>
"""


def generate(stage):
    origin = site_url().encode("utf-8")
    for url, source, lang, title in PAGES:
        directory = stage / url.strip("/")
        directory.mkdir(parents=True, exist_ok=True)
        data = (CONTENT / source).read_bytes()
        if url == "/":
            data = data.replace(b"{{PUBLIC_SITE_URL}}", origin)
        text = data.decode("utf-8")
        html = render_html(text, lang, title, url)
        if url == "/":
            data = logo.render_terminal(text).encode("utf-8")

        # Exclusive creation catches duplicate destinations before publishing.
        with (directory / "index.txt").open("xb") as output:
            output.write(data)
        (directory / "index.html").write_text(html, encoding="utf-8")

    # Pages serves 404.html automatically. The middleware selects 404.txt for curl.
    error = (CONTENT / "404.txt").read_bytes().replace(b"{{PUBLIC_SITE_URL}}", origin)
    (stage / "404.txt").write_bytes(error)
    html = render_html(error.decode("utf-8"), "en", "404 | Page not found", "/404")
    (stage / "404.html").write_text(html, encoding="utf-8")
    (stage / "assets").mkdir()
    shutil.copyfile(ROOT / "assets" / "style.css", stage / "assets" / "style.css")
    shutil.copyfile(ROOT / "_headers", stage / "_headers")


def build():
    # Finish generating every page before clearing the previous preview.
    with TemporaryDirectory(dir=ROOT, prefix=".build.") as tmp:
        stage = Path(tmp)
        generate(stage)

        # Refuse symbolic links and Windows junctions.
        PUBLIC.mkdir(exist_ok=True)
        info = PUBLIC.lstat()
        if not stat.S_ISDIR(info.st_mode) or (
            getattr(info, "st_file_attributes", 0)
            & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise OSError("public must be a real directory")

        for item in PUBLIC.iterdir():
            if item.is_symlink() or not item.is_dir():
                item.unlink()
            else:
                shutil.rmtree(item)

        for item in stage.iterdir():
            item.replace(PUBLIC / item.name)


if __name__ == "__main__":
    try:
        build()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Build stopped: {error}") from None

    print("Build completed successfully.")
