"""Fetch public GitHub data and render local SVGs, keeping good files on failure.

Usage: python scripts/update_profile.py {stats,activity,snake,all} [--bootstrap]
GitHub Actions provides GH_TOKEN. No network is used by --bootstrap.
"""
import argparse
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from html import escape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from art import ROOT, THEMES, svg, text, pulse_path

PROFILE=json.loads((ROOT / "profile.json").read_text())
USER=PROFILE["username"]
API="https://api.github.com"

def fetch(path, payload=None):
    token=os.environ.get("GH_TOKEN", "")
    headers={"Accept":"application/vnd.github+json", "X-GitHub-Api-Version":"2022-11-28", "User-Agent":"signal-systems-profile"}
    if token:headers["Authorization"]="Bearer "+token
    req=Request(API+path, data=None if payload is None else json.dumps(payload).encode(), headers=headers)
    with urlopen(req,timeout=35) as response:
        data=json.load(response)
    if isinstance(data,dict) and data.get("errors"):
        raise ValueError("GitHub returned GraphQL errors; preserving previous files")
    return data

def repositories():
    found=[]
    page=1
    while True:
        batch=fetch(f"/users/{quote(USER,safe='')}/repos?type=owner&sort=full_name&per_page=100&page={page}")
        if not isinstance(batch,list):raise ValueError("Invalid repository response")
        found.extend(batch)
        if len(batch)<100:break
        page+=1
    return found

def validate_svg(content):
    root=ET.fromstring(content)
    if root.tag!="{http://www.w3.org/2000/svg}svg":raise ValueError("Not an SVG")
    if len(content.encode())>=1_000_000:raise ValueError("SVG exceeds 1 MB")
    checked=re.sub(r'href="data:image/jpeg;base64,[A-Za-z0-9+/=]+"','',content)
    if re.search(r'<script|<foreignObject|(?:href|src)=[\"\'](?:https?:|//|data:)',checked,re.I):raise ValueError("SVG contains external/active content")

def commit_files(files):
    """Validate the whole batch before replacing files, with rollback on write error."""
    previous={}
    staged={}
    for name,content in files.items():
        if name.endswith(".svg"):validate_svg(content)
        elif name.endswith(".json"):json.loads(content)
    try:
        for name,content in files.items():
            path=ROOT/name
            path.parent.mkdir(parents=True,exist_ok=True)
            previous[path]=path.read_bytes() if path.exists() else None
            with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
                tmp.write(content.encode())
                staged[path]=Path(tmp.name)
        for path,tmp in staged.items():tmp.replace(path)
    except Exception:
        for path,content in previous.items():
            if content is None:path.unlink(missing_ok=True)
            else:path.write_bytes(content)
        raise
    finally:
        for tmp in staged.values():tmp.unlink(missing_ok=True)

def stats_assets(repos,languages,stamp):
    original=[r for r in repos if not r.get("fork") and not r.get("archived")]
    pushed=max((r.get("pushed_at") or "" for r in original),default="")[:10] or "unavailable"
    files={}
    for theme in THEMES:
        b=text(22,28,"PUBLIC WORK / SNAPSHOT",10,"mono dim")
        b+=text(22,79,str(len(original)),38,font_weight="500")+text(22,103,"non-fork, active repos",11,"mono dim")
        b+='<path d="M220 48V113" class="line"/>'
        b+=text(242,79,str(len(PROFILE["projects"])),38,font_weight="500")+text(242,103,"featured systems",11,"mono dim")
        b+=text(22,137,"LATEST REPO PUSH / "+pushed,9,"mono dim")
        b+=text(22,159,"FETCHED / "+stamp,9,"mono dim")
        files[f"assets/stats-{theme}.svg"]=svg(theme,444,180,"GitHub public repository snapshot",f"{len(original)} public non-fork unarchived repositories. {len(PROFILE['projects'])} featured systems. Latest push {pushed}. Fetched {stamp}. Repository counts include empty repositories; they are not an expertise score.",b,card=True)
        b=text(22,28,"TOP LANGUAGES / SOURCE BYTES",10,"mono dim")
        if languages is None:
            b+=text(22,74,"Awaiting first stats update",18,font_weight="500")+text(22,101,"No language totals fabricated.",11,"dim")
            b+=text(22,137,"ACTION / Update profile stats",10,"mono dim")
            desc="Language byte totals are unavailable until the first successful stats workflow."
        else:
            total=sum(languages.values())
            if total<=0:raise ValueError("Empty language totals; preserving previous assets")
            top=Counter(languages).most_common(5)
            for i,(name,count) in enumerate(top):
                y=57+i*22
                b+=text(22,y,name,11,"mono")
                b+=f'<rect x="135" y="{y-9}" width="220" height="8" rx="3" fill="var(--line)"/><rect x="135" y="{y-9}" width="{220*count/total:.2f}" height="8" rx="3" fill="var(--ac)" opacity="{1-i*.12:.2f}"/>'
                b+=text(420,y,f"{100*count/total:.1f}%",10,"mono dim",text_anchor="end")
            b+=text(22,171,"Non-fork, active repos · "+stamp,8.5,"mono dim")
            desc="GitHub language source bytes across public non-fork unarchived repositories. Generated code may be counted. Not time spent or proficiency. "+"; ".join(f"{n}: {100*c/total:.1f}%" for n,c in top)
        files[f"assets/languages-{theme}.svg"]=svg(theme,444,180,"Top repository languages",desc,b,card=True)
    return files

def stats(bootstrap=False):
    if bootstrap:
        snap=json.loads((ROOT/"data/bootstrap.json").read_text())
        return stats_assets(snap["repos"],None,snap["fetched_at"])
    repos=repositories()
    languages=Counter()
    # Each endpoint returns byte counts, not percentages. Pagination of repos is complete.
    for repo in repos:
        if repo.get("fork") or repo.get("archived"):continue
        values=fetch(f"/repos/{quote(USER,safe='')}/{quote(repo['name'],safe='')}/languages")
        if not isinstance(values,dict) or any(not isinstance(v,int) or v<0 for v in values.values()):raise ValueError("Invalid languages response")
        languages.update(values)
    stamp=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    files=stats_assets(repos,languages,stamp)
    files["data/stats.json"]=json.dumps({"fetched_at":stamp,"scope":"public non-fork unarchived repositories","repository_count":len([r for r in repos if not r.get('fork') and not r.get('archived')]),"language_bytes":dict(languages)},indent=2)+"\n"
    return files

def activity(bootstrap=False):
    if bootstrap:
        snap=json.loads((ROOT/"data/bootstrap.json").read_text());latest=snap["latest"];stamp=snap["fetched_at"]
    else:
        latest=[]
        for project in PROFILE["projects"]:
            name=project["slug"]
            rows=fetch(f"/repos/{quote(USER,safe='')}/{quote(name,safe='')}/commits?per_page=1")
            if not rows:raise ValueError("Featured repository has no commit data")
            c=rows[0]
            latest.append(dict(repo=name,date=c["commit"]["committer"]["date"],sha=c["sha"],message=c["commit"]["message"].split("\n")[0],url=c["html_url"]))
        stamp=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    latest=sorted(latest,key=lambda c:c["date"],reverse=True)[:5]
    files={}
    for theme in THEMES:
        b=text(22,27,"LATEST WORK / ONE COMMIT PER SYSTEM",10,"mono dim")
        for i,c in enumerate(latest):
            y=59+i*42
            label=next((p["name"] for p in PROFILE["projects"] if p["slug"]==c["repo"]),c["repo"])
            b+=text(22,y,c["date"][:10],10,"mono accent")+text(122,y,label,12,"mono")
            msg=c["message"]
            if len(msg)>64:msg=msg[:61]+"…"
            b+=text(122,y+17,msg,10,"mono dim")
        b+=text(22,278,"FETCHED / "+stamp+" · repository activity, all contributors",9,"mono dim")
        files[f"assets/latest-work-{theme}.svg"]=svg(theme,900,296,"Latest work across featured repositories","One latest default-branch commit per featured repository, including merges and all contributors; these are not exclusively commits authored by Krishna. "+"; ".join(c["date"][:10]+" "+c["repo"]+" "+c["message"] for c in latest),b,card=True)
    readme=(ROOT/"README.md").read_text()
    rows="\n".join(f"- `{c['date'][:10]}` [{c['repo']} · {c['sha'][:7]}]({c['url']}) — {c['message'].replace('[','').replace(']','').replace('<','&lt;').replace('>','&gt;')}" for c in latest)
    marker=r"(<!-- latest-work:start -->).*?(<!-- latest-work:end -->)"
    if len(re.findall(marker,readme,re.S))!=1:raise ValueError("README activity markers missing/duplicated")
    files["README.md"]=re.sub(marker,lambda m:m[1]+"\n"+rows+"\n"+m[2],readme,flags=re.S)
    files["data/activity.json"]=json.dumps({"fetched_at":stamp,"latest":latest},indent=2)+"\n"
    return files

def window(today):
    return today-timedelta(days=(today.weekday()+1)%7+25*7)

class CalendarHTML(HTMLParser):
    """Read exact counts from GitHub's dated cells and matching tooltip labels."""
    def __init__(self):
        super().__init__();self.dates={};self.labels={};self.target=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='td' and a.get('data-date') and a.get('id'):
            self.dates[a['id']]=a['data-date']
        if tag=='tool-tip' and a.get('for'):
            self.target=a['for'];self.labels[self.target]=''
    def handle_data(self,data):
        if self.target:self.labels[self.target]+=data
    def handle_endtag(self,tag):
        if tag=='tool-tip':self.target=None
    def counts(self):
        counts={}
        for key,day in self.dates.items():
            label=self.labels.get(key,'').strip()
            if label.startswith('No contributions on '):n=0
            else:
                match=re.match(r'^([\d,]+) contributions? on ',label)
                if not match:raise ValueError('Missing exact contribution tooltip')
                n=int(match[1].replace(',',''))
            counts[day]=n
        return counts

def public_contributions():
    req=Request(f'https://github.com/users/{quote(USER,safe="")}/contributions',headers={'User-Agent':'signal-systems-profile','Accept-Language':'en-US'})
    with urlopen(req,timeout=35) as response:html=response.read().decode('utf-8')
    parser=CalendarHTML();parser.feed(html)
    return parser.counts()

def fetch_contributions(today):
    start=window(today)
    query='''query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'''
    payload={"query":query,"variables":{"login":USER,"from":start.isoformat()+"T00:00:00Z","to":datetime.now(timezone.utc).isoformat()}}
    try:
        response=fetch("/graphql",payload)
        weeks=response["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        counts={d["date"]:d["contributionCount"] for w in weeks for d in w["contributionDays"]}
    except HTTPError as error:
        if error.code not in (401,403):raise
        # A public exact-count source avoids requiring broader token access.
        counts=public_contributions()
    # Missing past dates are an incomplete fetch, not zero contributions.
    for offset in range((today-start).days+1):
        value=counts.get((start+timedelta(days=offset)).isoformat())
        if not isinstance(value,int) or value<0:raise ValueError("Incomplete contribution response")
    return counts

def contribution_assets(counts,today,stamp):
    start=window(today)
    files={}
    valid=counts is not None
    max_count=max(counts.values(),default=0) if valid else 0
    total=sum(n for d,n in counts.items() if start.isoformat()<=d<=today.isoformat()) if valid else None
    for theme in THEMES:
        b=text(22,27,"CONTRIBUTIONS / 26 CALENDAR WEEKS",10,"mono dim")
        b+=text(22,50,f"{total} contributions" if valid else "Awaiting first contribution update",17,font_weight="500")
        b+=text(22,72,start.isoformat()+" → "+today.isoformat()+" · partial current week",9,"mono dim")
        active=[]
        for col in range(26):
            for row in range(7):
                d=start+timedelta(days=col*7+row)
                x,y=112+col*27,92+row*19
                n=counts.get(d.isoformat()) if valid and d<=today else None
                opacity=.18+.82*(n/max_count)**.5 if n and max_count else 1
                color="ac" if n else "line"
                cls="wave" if n else ""
                desc=(f"{d}: {n} contributions" if n is not None else f"{d}: future day" if d>today else f"{d}: data unavailable")
                b+=f'<rect x="{x}" y="{y}" width="22" height="14" rx="3" fill="var(--{color})" opacity="{opacity:.3f}" class="{cls}" style="animation-delay:-{col*.14:.2f}s"><title>{desc}</title></rect>'
                if n:active.append((col,row,x+11,y+7))
        for row,label in [(0,"SUN"),(2,"TUE"),(4,"THU"),(6,"SAT")]:b+=text(22,103+row*19,label,9,"mono dim")
        b+=text(22,251,"FETCHED / "+stamp if valid else "NO SYNTHETIC DATA / Run Update contribution grid and snake",9,"mono dim")
        b+=text(878,251,"LESS   ▪ ▪ ▪ ▪   MORE" if valid else "",9,"mono dim",text_anchor="end")
        css='.wave{transform-box:fill-box;transform-origin:center;animation:wave 6s ease-in-out infinite}@keyframes wave{50%{transform:scale(.86)}}'
        desc=f"Actual GitHub contribution counts from {start} to {today}. Future days are empty. Counts can include anonymized private activity when the account shares it. Fetched {stamp}." if valid else "No contribution data has been fetched. Empty cells are placeholders, not a zero-activity claim. Run the contribution workflow."
        files[f"assets/contributions-{theme}.svg"]=svg(theme,900,270,"Contribution calendar",desc,b,css,card=True)
        # Original snake follows real nonzero days in column-wise serpentine order.
        active.sort(key=lambda p:(p[0],p[1] if p[0]%2==0 else -p[1]))
        sb=b
        if len(active)>1:
            path="M"+" L".join(f"{x} {y}" for _,_,x,y in active)
            for i in range(5):sb+=pulse_path(path,i*.24,40,4.4-i*.45,"fg")
            x,y=active[0][2:]
            sb+=f'<circle class="still" cx="{x}" cy="{y}" r="4.4" fill="var(--fg)"/>'
        files[f"assets/snake-{theme}.svg"]=svg(theme,900,270,"Contribution snake",desc+" An original snake follows nonzero contribution days; it is decorative, not a performance metric.",sb,card=True)
    return files

def snake(bootstrap=False):
    today=datetime.now(timezone.utc).date()
    stamp=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    counts=None if bootstrap else fetch_contributions(today)
    files=contribution_assets(counts,today,stamp)
    if counts is not None:files["data/contributions.json"]=json.dumps({"fetched_at":stamp,"from":window(today).isoformat(),"to":today.isoformat(),"sources":["https://api.github.com/graphql",f"https://github.com/users/{USER}/contributions"],"daily_counts":{d:n for d,n in counts.items() if window(today).isoformat()<=d<=today.isoformat()}},indent=2)+"\n"
    return files

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("section",choices=["stats","activity","snake","all"])
    parser.add_argument("--bootstrap",action="store_true")
    args=parser.parse_args()
    failed=False
    for name in (["stats","activity","snake"] if args.section=="all" else [args.section]):
        try:
            files=globals()[name](args.bootstrap)
            commit_files(files)
            print(f"Updated {name}: {len(files)} files")
        except (HTTPError,URLError,TimeoutError,ValueError,KeyError,TypeError,OSError) as error:
            # Never dump request headers or a token into logs.
            print(f"{name} update failed ({type(error).__name__}); last successful files kept.",file=sys.stderr)
            failed=True
    return 1 if failed else 0

if __name__=="__main__":raise SystemExit(main())
