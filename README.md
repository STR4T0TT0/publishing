# STR4T0TT0

Infrastructure. Security. Engineering.

I write each page once in plain text. Open its URL in a browser for HTML
with clickable links, or use `curl` to read the original UTF-8 text.

- [Architecture](content/architecture/en.txt) · [Version française](content/architecture/fr.txt) — Why I built the site this way and what I gave up.
- [Reference](content/reference.txt) — A single page for testing multilingual text, charts and network diagrams.

## Preview locally

From the repository root, use Python 3 to rebuild `public/` and Node.js
with npm to run Cloudflare Pages locally.

```sh
python3 build.py
npx wrangler@4.177.0 pages dev public --ip 127.0.0.1 --port 8000 --compatibility-date=2026-12-17
```

Open [Reference](http://127.0.0.1:8000/reference/) in a browser, then try the same URL in another terminal.

```sh
curl -fsS http://127.0.0.1:8000/reference/
```

## License

[MIT](LICENSE) covers `build.py`, `functions/_middleware.js` and `_headers`.
I reserve all rights to my original writing, diagrams and the STR4T0TT0 logo.
