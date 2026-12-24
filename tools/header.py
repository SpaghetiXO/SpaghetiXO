"""Animated README header, dark and light: the spaghetti record spins, noodles run off it as
vibrating strings, and the name is written in one-line script, noodle by noodle.

Run: uv run --no-project --with Hershey-Fonts python header.py
Everything is visible without animation, and prefers-reduced-motion stops all of it.
"""
import math
import pathlib

from HersheyFonts import HersheyFonts

from noodle import fork, label, path, record, strand

W, H = 1200, 400
CX, CY, R = 205, 200, 168
THEMES = {
	"dark": dict(bg=("#3d1029", "#170814", "#0b050c"), check="#ff6a3d", check_op=0.05, text="#ffe7ab", sub="#e2a99a", glow=0.55),
	"light": dict(bg=("#fffaf0", "#fdf0dc", "#f8e2c4"), check="#c8321f", check_op=0.10, text="#6b1a10", sub="#7a3a1c", glow=0.30),
}


def name_strokes(x0, y0, scale):
	f = HersheyFonts()
	f.load_default_font("scripts")
	strokes = [list(s) for s in f.strokes_for_text("SpaghetiXO")]
	ys = [y for s in strokes for _, y in s]
	xs = [x for s in strokes for x, _ in s]
	mid = (min(ys) + max(ys)) / 2
	return [[(x0 + (x - min(xs)) * scale, y0 + (y - mid) * scale) for x, y in s] for s in strokes], (max(xs) - min(xs)) * scale


def string_path(y, amp, waves, phase):
	"""A plucked string from the record's rim to past the right edge; still at the rim."""
	x0, x1, n = CX + R * 0.8, W + 30, 34
	pts = []
	for i in range(n + 1):
		t = i / n
		env = math.sin(min(1, t * 2.2) * math.pi / 2) ** 2
		pts.append((x0 + (x1 - x0) * t, y + env * amp * math.sin(2 * math.pi * waves * t + phase)))
	return path(pts)


def build(theme):
	c = THEMES[theme]
	strings = []
	for i in range(5):
		y, amp, waves, dur = 300 + i * 13, 17 - i * 1.6, 3.2 + i * 0.7, 2.4 + i * 0.35
		frames = [string_path(y, amp, waves, -2 * math.pi * k / 8) for k in range(9)]
		anim = f'<animate attributeName="d" dur="{dur:.2f}s" repeatCount="indefinite" values="{";".join(frames)}"/>'
		# SMIL ignores prefers-reduced-motion, so a still copy is swapped in by CSS instead.
		strings.append(f'<g class="move">{strand(frames[0], 9, inner=anim)}</g><g class="still">{strand(frames[0], 9)}</g>')
	strokes, width = name_strokes(430, 150, 4.55)
	letters, delay = [], 0.3
	for s in strokes:
		length = sum(math.dist(a, b) for a, b in zip(s, s[1:]))
		dur = max(0.12, length / 900)
		letters.append(strand(path(s), 13, extra=f'pathLength="1" class="w" style="animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s"'))
		delay += dur * 0.82
	checks = f'<pattern id="ck" width="56" height="56" patternUnits="userSpaceOnUse"><path d="M0 0H28V56H0ZM0 0H56V28H0Z" fill="{c["check"]}" fill-opacity="{c["check_op"]}"/></pattern>'
	return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="SpaghetiXO, written in spaghetti beside a spinning spaghetti record">
<title>SpaghetiXO</title>
<style>
.spin{{animation:spin 9s linear infinite}}
.arm{{animation:arm 4.5s ease-in-out infinite}}
.w{{stroke-dasharray:1 1.2;animation:write 1s cubic-bezier(.4,.1,.4,1) both}}
.sub{{font:500 23px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;letter-spacing:.5px}}
.still{{display:none}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes arm{{50%{{transform:rotate(1.6deg)}}}}
@keyframes write{{from{{stroke-dashoffset:1.1;opacity:0}}8%{{opacity:1}}to{{stroke-dashoffset:0}}}}
@media (prefers-reduced-motion:reduce){{.spin,.arm,.w{{animation:none}}.move{{display:none}}.still{{display:inline}}}}
</style>
<defs><radialGradient id="bg" cx=".17" cy=".5" r=".95"><stop offset="0" stop-color="{c["bg"][0]}"/><stop offset=".55" stop-color="{c["bg"][1]}"/><stop offset="1" stop-color="{c["bg"][2]}"/></radialGradient>
<radialGradient id="gl"><stop offset="0" stop-color="#ff6a3d" stop-opacity="{c["glow"]}"/><stop offset="1" stop-color="#ff6a3d" stop-opacity="0"/></radialGradient>
<filter id="s" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-opacity=".45"/></filter>{checks}
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>
<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#ck)"/>
<circle cx="{CX}" cy="{CY}" r="{R * 1.5:.0f}" fill="url(#gl)"/>
<g fill="none" stroke-linecap="round">{"".join(strings)}</g>
<g transform="translate({CX} {CY})"><circle cy="8" r="{R * 0.96:.0f}" fill="#000" opacity=".35"/><g class="spin">{record(R)}{label(R * 0.42)}</g></g>
<g transform="translate({CX + 90} {CY + 62}) rotate(-52)"><g class="arm" filter="url(#s)">{fork(250)}</g></g>
<g fill="none" stroke-linecap="round" stroke-linejoin="round" filter="url(#s)">{"".join(letters)}</g>
<text class="sub" x="432" y="262" fill="{c["sub"]}">makes music. makes software. orders seconds.</text></g></svg>'''


out = pathlib.Path(__file__).parent.parent / "assets"
for t in THEMES:
	svg = build(t)
	(out / f"spaghetti-{t}.svg").write_text(svg)
	print(t, len(svg))
