from html import escape

NAME = "STR4T0TT0"

GLYPHS = {
    3: {
        "S": (
            "▞▀▀",
            "▀█▄",
            "▄▄▞",
        ),
        "T": (
            "▀█▀",
            " █ ",
            " █ ",
        ),
        "R": (
            "▛▀▜",
            "▛▜▀",
            "▌▝▙",
        ),
        "4": (
            "▌ █",
            "▀▀█",
            "  █",
        ),
        "0": (
            "▛▀▜",
            "▌╱▐",
            "▙▄▟",
        ),
    },
    5: {
        "S": (
            "▄████",
            "█▌   ",
            "▀███▄",
            "   ▐█",
            "████▀",
        ),
        "T": (
            "▄████",
            " ▐█▌ ",
            " ▐█▌ ",
            " ▐█▌ ",
            " ▐█▌ ",
        ),
        "R": (
            "████▄",
            "█▌ ▐█",
            "████▀",
            "█▌▜█▄",
            "█▌ ▐█",
        ),
        "4": (
            "▄▖ ▐█",
            "█▌ ▐█",
            "▀████",
            "   ▐█",
            "   ▐█",
        ),
        "0": (
            "▄███▄",
            "█  ╱█",
            "█ ╱ █",
            "█╱  █",
            "▀███▀",
        ),
    },
    7: {
        "S": (
            " ▄█████",
            "██     ",
            "██     ",
            "▀█████▄",
            "     ██",
            "     ██",
            "█████▀ ",
        ),
        "T": (
            "▄██████",
            "  ▐█▌  ",
            "  ▐█▌  ",
            "  ▐█▌  ",
            "  ▐█▌  ",
            "  ▐█▌  ",
            "  ▐█▌  ",
        ),
        "R": (
            "██████▄",
            "██   ██",
            "██   ██",
            "██████▀",
            "██ ██▄ ",
            "██  ██▄",
            "██   ██",
        ),
        "4": (
            "▄█   ██",
            "██   ██",
            "██   ██",
            "▀██████",
            "     ██",
            "     ██",
            "     ██",
        ),
        "0": (
            "▄█████▄",
            "██   ██",
            "██  ╱██",
            "██ ╱ ██",
            "██╱  ██",
            "██   ██",
            "▀█████▀",
        ),
    },
    9: {
        "S": (
            " ▄███████",
            "██       ",
            "██       ",
            "██       ",
            "▀███████▄",
            "       ██",
            "       ██",
            "       ██",
            "███████▀ ",
        ),
        "T": (
            "▄████████",
            "   ▐█▌   ",
            "   ▐█▌   ",
            "   ▐█▌   ",
            "   ▐█▌   ",
            "   ▐█▌   ",
            "   ▐█▌   ",
            "   ▐█▌   ",
            "   ▐█▌   ",
        ),
        "R": (
            "████████▄",
            "██     ██",
            "██     ██",
            "██     ██",
            "████████▀",
            "██ ██▄   ",
            "██  ▀██  ",
            "██    ██ ",
            "██     ██",
        ),
        "4": (
            "▄█     ██",
            "██     ██",
            "██     ██",
            "██     ██",
            "▀████████",
            "       ██",
            "       ██",
            "       ██",
            "       ██",
        ),
        "0": (
            "▄███████▄",
            "██     ██",
            "██    ╱██",
            "██   ╱ ██",
            "██  ╱  ██",
            "██ ╱   ██",
            "██╱    ██",
            "██     ██",
            "▀███████▀",
        ),
    },
}


def render_logo(size):
    if size not in GLYPHS:
        raise ValueError(f"Unknown logo size: {size}")
    glyphs = GLYPHS[size]
    for letter, rows in glyphs.items():
        if len(rows) != size or any(len(row) != size for row in rows):
            raise ValueError(f"Invalid {size}x{size} glyph: {letter}")
    return "\n".join(
        " ".join(glyphs[letter][row] for letter in NAME)
        for row in range(size)
    )


MARKER = "{{LOGO}}"


def render_terminal(text):
    return text.replace(MARKER, render_logo(3), 1)


def render_web(text):
    marker, separator, body = text.partition("\n\n")
    if marker != MARKER or not separator or MARKER in body:
        raise ValueError(f"Expected a single {MARKER} block at the start of the homepage")
    logo = (
        f'<div class="wordmark" role="img" aria-label="{escape(NAME)}">'
        f'<pre class="compact" aria-hidden="true">{escape(render_logo(5))}</pre>'
        f'<pre class="standard" aria-hidden="true">{escape(render_logo(7))}</pre>'
        '</div>'
    )
    return logo, body


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description="Print the STR4T0TT0 logo.")
    parser.add_argument("size", type=int, choices=sorted(GLYPHS))
    print(render_logo(parser.parse_args().size))
