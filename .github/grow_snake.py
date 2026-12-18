"""Make the Platane/snk snake grow while it eats: up to EXTRA tail segments on top of its 4."""
import re
import sys

EXTRA = 6
STEP_MS = 100  # snk moves the snake one cell per 100 ms


def grow(svg):
    tail = re.search(r'<rect class="s s3"([^>]*)/>', svg)
    duration = re.search(r"\.s\{[^}]*?(\d+)ms", svg)
    assert tail and duration, "snk changed its SVG format"
    total = int(duration[1])
    eaten = sorted(float(t) for t in re.findall(r"@keyframes c\w+\{([\d.]+)%", svg))
    extra = min(EXTRA, len(eaten))
    css = rects = ""
    for i in range(extra):
        born = eaten[(i + 1) * len(eaten) // (extra + 1)]
        # After the last meal the tail shrinks back, so the loop restarts with 4 segments.
        gone = eaten[-1] + (100 - eaten[-1]) * (extra - i) / (extra + 1)
        # A new segment repeats the path of the old tail, a few cells later.
        delay = (i + 1) * STEP_MS - total
        css += (
            f"@keyframes g{i}{{0%,{born:.2f}%{{opacity:0}}{born + 0.01:.2f}%,{gone:.2f}%{{opacity:1}}"
            f"{gone + 0.01:.2f}%,100%{{opacity:0}}}}"
            f".s.g{i}{{opacity:0;animation-name:s3,g{i};animation-delay:{delay}ms,0ms}}"
        )
        rects += f'<rect class="s g{i}"{tail[1]}/>'
    svg = svg.replace("</style>", css + "</style>", 1)
    return svg.replace('<rect class="s s0"', rects + '<rect class="s s0"', 1)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            svg = grow(f.read())
        assert 'class="s g0"' in svg or "@keyframes c" not in svg, path
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
