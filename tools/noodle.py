"""Shared drawing kit: spaghetti strands, the noodle record and the fork, as SVG strings.

Every strand is one path stroked three times (edge, body, shine), which is what makes a flat
line read as a round noodle. Seeded, so the same picture comes out every run.
"""
import math
import random

EDGE, BODY, SHINE = "#8a4b12", "#f0bd5a", "#ffe7ab"
SAUCE, SAUCE_DARK, SAUCE_HOT = "#c8321f", "#7d1710", "#ff6a3d"
BASIL, STEEL, STEEL_DARK, STEEL_LIGHT = "#4f9a4a", "#c9ced8", "#5d6574", "#f7f9fc"


def path(pts, closed=False):
	"""Smooth curve through the points (Catmull-Rom written as cubic Beziers)."""
	n = len(pts)
	at = (lambda i: pts[i % n]) if closed else (lambda i: pts[min(max(i, 0), n - 1)])
	d = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
	for i in range(n if closed else n - 1):
		p0, p1, p2, p3 = at(i - 1), at(i), at(i + 1), at(i + 2)
		d.append(
			f"C{p1[0] + (p2[0] - p0[0]) / 6:.1f} {p1[1] + (p2[1] - p0[1]) / 6:.1f} "
			f"{p2[0] - (p3[0] - p1[0]) / 6:.1f} {p2[1] - (p3[1] - p1[1]) / 6:.1f} {p2[0]:.1f} {p2[1]:.1f}"
		)
	return "".join(d) + ("Z" if closed else "")


def strand(d, w, extra="", inner=""):
	"""One noodle. `inner` (an animation) is repeated in all three strokes so they stay together."""
	out = []
	for color, width, shift, op in ((EDGE, w, 0, 1), (BODY, w * 0.74, 0, 1), (SHINE, w * 0.2, -w * 0.15, 0.85)):
		t = f' transform="translate({shift * 0.6:.2f} {shift:.2f})"' if shift else ""
		o = f' opacity="{op}"' if op != 1 else ""
		body = f">{inner}</path>" if inner else "/>"
		out.append(f'<path d="{d}" stroke="{color}" stroke-width="{width:.2f}"{t}{o} {extra}{body}')
	return "".join(out)


def record(r, seed=7, w=None):
	"""A record of spaghetti centred on 0,0: arcs of noodle laid around the label in tangled order."""
	rnd = random.Random(seed)
	w = w or r * 0.062
	arcs = []
	rings = 13
	for i in range(rings):
		base = r * (0.40 + 0.555 * i / (rings - 1))
		a, end = rnd.uniform(0, 6.28), 0
		start = a
		while end < 2 * math.pi - 0.2:
			span = rnd.uniform(1.5, 3.6)
			drift = rnd.uniform(-0.055, 0.055) * r
			k, ph, amp = rnd.randint(2, 5), rnd.uniform(0, 6.28), rnd.uniform(0.006, 0.02) * r
			steps = max(6, int(span * 5))
			pts = []
			for s in range(steps + 1):
				t = s / steps
				th = start + end + span * t * 1.08
				rr = base + drift * math.sin(math.pi * t) + amp * math.sin(k * th + ph)
				rr = min(rr, r * 0.955)
				pts.append((rr * math.cos(th), rr * math.sin(th)))
			arcs.append(pts)
			end += span
	rnd.shuffle(arcs)
	noodles = "".join(strand(path(p), w * rnd.uniform(0.9, 1.08)) for p in arcs)
	sauce = []
	for _ in range(15):
		th, rr, s = rnd.uniform(0, 6.28), rnd.uniform(0.48, 0.9) * r, rnd.uniform(0.012, 0.034) * r
		x, y = rr * math.cos(th), rr * math.sin(th)
		sauce.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{s * 1.3:.1f}" ry="{s:.1f}" fill="{SAUCE}" stroke="{SAUCE_DARK}" stroke-width="{s * 0.3:.1f}"/>')
	leaves = []
	for th, rr in ((0.7, 0.66), (2.9, 0.78), (4.6, 0.6)):
		x, y, s = rr * r * math.cos(th), rr * r * math.sin(th), r * 0.075
		leaves.append(
			f'<g transform="translate({x:.1f} {y:.1f}) rotate({math.degrees(th) + 40:.0f}) scale({s:.2f})">'
			f'<path d="M-1.2 0C-.6-.9.7-.8 1.3 0C.7.8-.6.9-1.2 0Z" fill="{BASIL}" stroke="#1f5a2a" stroke-width=".14"/>'
			f'<path d="M-1 0H1" stroke="#a8d58f" stroke-width=".1"/></g>'
		)
	return (
		f'<circle r="{r * 0.955:.1f}" fill="#2a0f0a"/><g fill="none" stroke-linecap="round">{noodles}</g>'
		+ "".join(sauce) + "".join(leaves)
	)


def label(r, uid="l"):
	"""Sauce-red centre label with XO cut as two noodles."""
	w = r * 0.19
	x = r * 0.62
	h = r * 0.36
	letters = (
		strand(path([(-x, -h), (-x * 0.56, -h * 0.1), (-x * 0.08, h)]), w)
		+ strand(path([(-x * 0.06, -h), (-x * 0.52, h * 0.05), (-x, h)]), w)
		+ strand(path([(x * 0.6 + r * 0.29 * math.cos(t * math.pi / 6), h * 1.02 * math.sin(t * math.pi / 6)) for t in range(12)], True), w)
	)
	return (
		f'<radialGradient id="{uid}" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="{SAUCE_HOT}"/>'
		f'<stop offset=".5" stop-color="{SAUCE}"/><stop offset="1" stop-color="{SAUCE_DARK}"/></radialGradient>'
		f'<circle r="{r:.1f}" fill="url(#{uid})" stroke="#3a0b07" stroke-width="{r * 0.05:.1f}"/>'
		f'<circle r="{r * 0.88:.1f}" fill="none" stroke="#ffb08a" stroke-opacity=".45" stroke-width="{r * 0.018:.2f}"/>'
		f'<g fill="none" stroke-linecap="round" stroke-linejoin="round">{letters}</g>'
	)


def fork(length, uid="f"):
	"""A fork lying along +x, tines at the origin, handle to the right. The tonearm."""
	L = length
	t = L * 0.034
	gap = L * 0.047
	tines = "".join(
		f'<path d="M0 {gap * (i - 1.5):.1f}H{L * 0.2:.1f}" stroke-width="{t:.1f}"/>' for i in range(4)
	)
	head = (
		f"M{L * 0.17:.1f} {-gap * 1.5 - t / 2:.1f}C{L * 0.27:.1f} {-gap * 1.5 - t / 2:.1f} {L * 0.3:.1f} {-t * 0.6:.1f} {L * 0.4:.1f} {-t * 0.55:.1f}"
		f"L{L * 0.86:.1f} {-t * 0.8:.1f}C{L:.1f} {-t * 1.5:.1f} {L:.1f} {t * 1.5:.1f} {L * 0.86:.1f} {t * 0.8:.1f}"
		f"L{L * 0.4:.1f} {t * 0.55:.1f}C{L * 0.3:.1f} {t * 0.6:.1f} {L * 0.27:.1f} {gap * 1.5 + t / 2:.1f} {L * 0.17:.1f} {gap * 1.5 + t / 2:.1f}Z"
	)
	return (
		f'<linearGradient id="{uid}" x1="0" y1="{-gap * 2:.1f}" x2="0" y2="{gap * 2:.1f}" gradientUnits="userSpaceOnUse">'
		f'<stop offset="0" stop-color="{STEEL_LIGHT}"/><stop offset=".45" stop-color="{STEEL}"/><stop offset="1" stop-color="{STEEL_DARK}"/></linearGradient>'
		f'<g stroke="url(#{uid})" stroke-linecap="round" fill="none">{tines}</g><path d="{head}" fill="url(#{uid})" stroke="{STEEL_DARK}" stroke-width="{t * 0.12:.1f}"/>'
	)
