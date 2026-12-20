"""Structural checks for deliverable SVGs and GitHub README image markup."""
from html.parser import HTMLParser
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from art import ROOT
from update_profile import validate_svg

class Images(HTMLParser):
    def __init__(self):super().__init__();self.images=[];self.sources=[];self.links=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=="img":self.images.append(attrs)
        if tag=="source":self.sources.append(attrs)
        if tag=="a" and attrs.get("href"):self.links.append(attrs['href'])

def validate():
    errors=[]
    paths=sorted((ROOT/"assets").glob("*.svg"))
    for path in paths:
        try:
            raw=path.read_text();validate_svg(raw);node=ET.fromstring(raw)
            assert node.find("{http://www.w3.org/2000/svg}title") is not None,"missing title"
            assert node.find("{http://www.w3.org/2000/svg}desc") is not None,"missing desc"
            assert "prefers-reduced-motion:reduce" in raw,"missing reduced-motion rule"
            assert not re.search(r'@import|https?://(?!www\.w3\.org/2000/svg)|<foreignObject',raw,re.I),"external dependency"
            for image in node.findall('.//{http://www.w3.org/2000/svg}image'):
                assert re.fullmatch(r'data:image/jpeg;base64,[A-Za-z0-9+/=]+',image.get('href','')), "image must be embedded JPEG"
            assert 'viewBox="' in raw,"missing scalable viewBox"
            suffix="-light.svg" if path.name.endswith("-dark.svg") else "-dark.svg"
            other=re.sub(r'-(dark|light)\.svg$',suffix,path.name)
            assert (path.parent/other).exists(),"missing theme counterpart"
        except (AssertionError,ValueError,ET.ParseError) as e:errors.append(f"{path.name}: {e}")
    readme=(ROOT/"README.md").read_text();parser=Images();parser.feed(readme)
    for attrs in parser.images:
        if not attrs.get('alt','').strip():errors.append('Image missing descriptive alt text')
        if not (ROOT/attrs.get('src','')).is_file():errors.append('Missing image: '+attrs.get('src',''))
    for attrs in parser.sources:
        if not (ROOT/attrs.get('srcset','')).is_file():errors.append('Missing picture source')
    if re.search(r'<script|<style|\sstyle=',readme,re.I):errors.append('README contains stripped JS/CSS')
    if readme.count('<!-- latest-work:start -->')!=1 or readme.count('<!-- latest-work:end -->')!=1:errors.append('Activity markers missing/duplicated')
    if len(paths)<40:errors.append('Incomplete asset set')
    if errors:raise SystemExit('\n'.join(errors))
    print(f"PASS: {len(paths)} SVGs; all theme pairs, XML, size, self-containment, reduced-motion rules and {len(parser.images)} image alts/sources checked.")

if __name__=='__main__':validate()
