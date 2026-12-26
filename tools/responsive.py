import argparse
import json
import webbrowser
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PUBLIC = TOOLS.parent / "public"
REPORT = TOOLS / "responsive-report.html"


def collect_pages(root):
    css = (root / "assets/style.css").read_text(encoding="utf-8")
    if not css.strip() or "</style" in css.lower():
        raise ValueError("Invalid assets/style.css")
    link = '<link rel="stylesheet" href="/assets/style.css">'
    pages = {}
    for path in sorted(root.rglob("*.html")):
        relative = path.relative_to(root)
        url = "/" + relative.as_posix()
        if path.name == "index.html":
            url = url[:-len("index.html")]
        source = path.read_text(encoding="utf-8")
        if source.count(link) != 1:
            raise ValueError(f"{url} requires one link to /assets/style.css")
        pages[url] = source.replace(link, "<style>" + css + "</style>")
    if "/" not in pages:
        raise ValueError("Missing public/index.html")
    return dict(sorted(pages.items(), key=lambda item: (item[0] == "/404.html", item[0])))


def render(pages):
    template = (TOOLS / "responsive.html").read_text(encoding="utf-8")
    data = json.dumps(pages, ensure_ascii=False).replace("<", "\\u003c")
    return template.replace("__PAGES__", data, 1)


def main():
    parser = argparse.ArgumentParser(description="Check the latest static build in a browser.")
    parser.add_argument("--no-open", action="store_true", help="Generate the report without opening it")
    args = parser.parse_args()
    try:
        pages = collect_pages(PUBLIC)
        REPORT.write_text(render(pages), encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Report not generated: {error}. Run python3 build.py first.\n")
    print(f"{len(pages)} pages ready. Checks run in the browser.\n{REPORT}")
    if not args.no_open:
        webbrowser.open(REPORT.as_uri())


if __name__ == "__main__":
    main()
