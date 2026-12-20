"""Original SVG primitives shared by artwork and telemetry; standard library only."""
from html import escape
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
THEMES = {
    "dark": dict(bg="#0E0F0D", card="#161814", line="#262922", fg="#ECEAE3", dim="#8D8F86", ac="#FF6B3D", actext="#FF6B3D", onac="#0E0F0D"),
    "light": dict(bg="#F4F2EC", card="#FFFFFF", line="#D9D6CC", fg="#14150F", dim="#6B6D63", ac="#E5532A", actext="#B83F1E", onac="#14150F"),
}

def text(x, y, value, size=13, cls="", **attrs):
    rest = " ".join(f'{k.replace("_", "-")}="{escape(str(v), quote=True)}"' for k, v in attrs.items())
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" {rest}>{escape(str(value))}</text>'

def svg(theme, width, height, title, desc, body, css="", card=False):
    t = THEMES[theme]
    colors = ":root{" + ";".join(f"--{k}:{v}" for k,v in t.items()) + "}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>
<style>{colors}
text{{font-family:system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;fill:var(--fg)}}
.mono{{font-family:ui-monospace,'SFMono-Regular',Consolas,'Liberation Mono',monospace;letter-spacing:.035em}}
.dim{{fill:var(--dim)}}.accent{{fill:var(--actext)}}.line{{stroke:var(--line);fill:none}}.signal{{stroke:var(--ac);fill:none}}
.still{{display:none}}
{css}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}.motion{{display:none!important}}.still{{display:inline!important}}.role{{opacity:0!important;transform:none!important}}.role.first{{opacity:1!important}}}}
</style>
<rect width="{width}" height="{height}" rx="14" fill="var(--{'card' if card else 'bg'})"/>
{body}
</svg>'''

def write_asset(name, content):
    ET.fromstring(content)
    if len(content.encode()) >= 1_000_000:
        raise ValueError(f"Asset exceeds 1 MB: {name}")
    checked = re.sub(r'href="data:image/jpeg;base64,[A-Za-z0-9+/=]+"', '', content)
    if re.search(r'<script|<foreignObject|(?:href|src)=[\"\'](?:https?:|//|data:)', checked, re.I):
        raise ValueError(f"Non-self-contained SVG: {name}")
    path = ROOT / "assets" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".svg.tmp")
    temp.write_text(content)
    temp.replace(path)

def pulse_path(path, delay=0, duration=6, radius=2, color="ac"):
    # SMIL is isolated in .motion, hidden entirely for reduced motion.
    return f'''<g class="motion"><circle r="{radius}" fill="var(--{color})" opacity="0">
<animateMotion path="{path}" dur="{duration}s" begin="{delay}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keyPoints="0;1" keySplines=".65 0 .35 1"/>
<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.12;.82;1" dur="{duration}s" begin="{delay}s" repeatCount="indefinite"/>
</circle></g>'''
