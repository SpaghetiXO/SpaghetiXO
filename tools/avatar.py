"""Profile picture: the spaghetti record under a fork tonearm. Writes assets/avatar.svg."""
import pathlib

from noodle import fork, label, record

R = 452
svg = (
	'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">'
	'<radialGradient id="bg" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#4a1430"/><stop offset=".6" stop-color="#1d0a1b"/><stop offset="1" stop-color="#0b050c"/></radialGradient>'
	'<filter id="s" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="16" stdDeviation="16" flood-opacity=".65"/></filter>'
	'<rect width="1000" height="1000" fill="url(#bg)"/>'
	f'<g transform="translate(500 500)"><g filter="url(#s)">{record(R)}</g><g filter="url(#s)">{label(R * 0.42)}</g></g>'
	f'<g transform="translate(712 652) rotate(-50)" filter="url(#s)">{fork(560)}</g>'
	"</svg>"
)
out = pathlib.Path(__file__).parent.parent / "assets" / "avatar.svg"
out.write_text(svg)
print(out, len(svg))
