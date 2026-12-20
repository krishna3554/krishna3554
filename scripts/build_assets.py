"""Generate the original Signal / Systems Lab artwork. No network or packages."""
import json
import math
import textwrap
from html import escape
from art import ROOT, THEMES, svg, text, pulse_path, write_asset

PROFILE = json.loads((ROOT / "profile.json").read_text())

def lines(value, width, x, y, size=13, cls="dim", step=19):
    return "".join(text(x, y+i*step, line, size, cls) for i,line in enumerate(textwrap.wrap(value, width)))

def graph():
    hubs=[(200,120,"DMA"),(480,120,"GeoReasoner"),(535,265,"Nitivayu"),(340,340,"MedQueueAI"),(145,265,"NeuroVision AI")]
    tools=[(90,70,"MCP",0),(215,35,"LangGraph",0),(75,160,"SQLite",0),(340,60,"FastAPI",0),
           (590,65,"React",1),(470,30,"OR-Tools",1),(600,150,"PyTorch",1),
           (615,225,"Temporal",2),(615,315,"pgvector",2),(555,365,"Redis",2),
           (255,392,"XGBoost",3),(340,405,"SHAP",3),(430,390,"SimPy",3),
           (50,225,"MONAI",4),(45,310,"Next.js",4),(75,370,"PyTorch",4)]
    out=['<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".8" fill="var(--dim)" opacity=".22"/></pattern></defs>',
         '<rect x="0" y="0" width="640" height="420" fill="url(#dots)"/>']
    for i,r in enumerate((105,190)):
        out.append(f'<circle cx="340" cy="210" r="{r}" class="line orbit orbit{i}" stroke-dasharray="2 9"/>')
    for i,(x,y,name) in enumerate(hubs):
        path=f'M340 210 L{x} {y}'
        out.append(f'<path d="{path}" stroke="var(--dim)" opacity=".45" fill="none"/>')
        out.append(pulse_path(path,i*.85,6.5,2.5))
    for i,(x,y,name,h) in enumerate(tools):
        hx,hy,_=hubs[h]
        path=f'M{hx} {hy} L{x} {y}'
        out.append(f'<path d="{path}" class="line"/>')
        out.append(pulse_path(path,i*.29,8.5,1.7,"fg"))
        if name=="FastAPI":
            out.append('<path d="M480 120 L340 60" class="line"/>')
        out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="var(--bg)" stroke="var(--dim)"/>')
        out.append(text(x,y-10,name,10.5,"mono dim",text_anchor="middle"))
    for path,label,x,y,rot in [('M200 120 Q340 81 480 120','agent state',340,102,0),
                               ('M480 120 Q570 155 535 265','evidence to action',545,181,65),
                               ('M340 340 Q230 348 145 265','explainability',233,327,20)]:
        out.append(f'<path d="{path}" class="signal idea" stroke-dasharray="3 7" opacity=".5"/>')
        out.append(f'<g transform="rotate({rot} {x} {y})"><rect x="{x-64}" y="{y-11}" width="128" height="16" fill="var(--bg)"/>{text(x,y,label,9,"mono dim",text_anchor="middle")}</g>')
    for i,(x,y,name) in enumerate(hubs):
        out.append(f'<g transform="translate({x} {y})"><circle r="18" stroke="var(--dim)" fill="var(--bg)" stroke-dasharray="2 5" class="hub-ring" style="animation-delay:-{i*7}s"/><circle r="5" fill="var(--ac)" class="breathe" style="animation-delay:-{i*.8}s"/><circle r="2" fill="var(--fg)"/></g>')
        width=len(name)*7.1+14
        out.append(f'<rect x="{x-width/2}" y="{y+24}" width="{width}" height="19" rx="3" fill="var(--bg)"/>')
        out.append(text(x,y+37,name,11.5,"mono",text_anchor="middle"))
    out.append('<circle cx="340" cy="210" r="29" fill="var(--fg)"/>')
    avatar=(ROOT / 'assets/avatar.data-uri.txt').read_text().strip()
    out.append('<defs><clipPath id="avatar-clip"><circle cx="340" cy="210" r="28"/></clipPath></defs>')
    out.append(f'<image x="312" y="182" width="56" height="56" href="{avatar}" clip-path="url(#avatar-clip)" preserveAspectRatio="xMidYMid slice"><title>Krishna Lokhande’s GitHub profile photo</title></image>')
    out.append('<circle cx="340" cy="210" r="29" fill="none" stroke="var(--fg)" stroke-width="2"/>')
    return "".join(out)

HERO_CSS='''
.orbit{transform-origin:340px 210px;animation:orbit 60s linear infinite}.orbit1{animation-duration:90s;animation-direction:reverse}
.hub-ring{transform-origin:0 0;animation:orbit 72s linear infinite}
.breathe{animation:breathe 5s cubic-bezier(.65,0,.35,1) infinite}
.idea{animation:ideas 12s cubic-bezier(.65,0,.35,1) infinite}
.role{opacity:0;animation:role 12s cubic-bezier(.65,0,.35,1) infinite}
.dot{animation:dot 5s ease-in-out infinite}
@keyframes orbit{to{transform:rotate(360deg)}}
@keyframes breathe{50%{transform:scale(1.35)}}
@keyframes ideas{50%{stroke-dashoffset:-22}}
@keyframes dot{50%{opacity:.35}}
@keyframes role{0%{opacity:0;transform:translateY(8px)}4%,21%{opacity:1;transform:translateY(0)}25%,100%{opacity:0;transform:translateY(-8px)}}
'''

def hero(theme, mobile=False):
    w,h=(420,650) if mobile else (900,442)
    b=text(28,36,"PORTFOLIO / 2026 / PUNE, IN",10.5,"mono dim",letter_spacing="1.4")
    b+=text(28,107,"Krishna",44,font_weight="500",letter_spacing="-1.8")+text(28,154,"Lokhande",44,font_weight="500",letter_spacing="-1.8")
    roles=["Builds memory for agents","Ships backend systems","Makes models explain themselves","Turns evidence into decisions"]
    for i,role in enumerate(roles):
        b+=f'<g class="role {"first" if i==0 else ""}" style="animation-delay:{i*3}s">'+text(28,200,f"0{i+1}",11,"mono accent")+text(56,200,role,12.2)+"</g>"
    b+='<rect x="28" y="222" width="286" height="30" rx="15" fill="var(--card)" stroke="var(--line)"/><circle cx="43" cy="237" r="3" class="dot" fill="var(--ac)"/>'
    b+=text(54,241,PROFILE["focus"],10.4,"mono")
    b+=text(28,282,"Systems engineering",12,"dim")+text(28,302,"Agent memory · Applied ML",12,"dim")
    b+=text(28,340,"In abundance of intelligence,",12,"dim")+text(28,359,"extracting real value.",12,"dim")
    if mobile:
        # Mobile keeps the identity above a separately scaled full graph.
        b=b.replace('y="340"','y="324"').replace('y="359"','y="342"')
        b+='<g transform="translate(8 367) scale(.63)">'+graph()+'</g>'
        b+=text(28,632,"SIGNAL / SYSTEMS LAB",10,"mono dim",letter_spacing="1.5")
    else:
        b+='<path d="M329 28 V414" class="line"/>'
        b+='<g transform="translate(342 27) scale(.825)">'+graph()+'</g>'
        b+=text(28,416,"SIGNAL / SYSTEMS LAB",10,"mono dim",letter_spacing="1.5")
        b+=text(869,416,"MEMORY → EVIDENCE → ACTION",9.5,"mono dim",text_anchor="end")
    return svg(theme,w,h,"Krishna Lokhande — Signal / Systems Lab", "Systems engineering, agent memory and applied ML in Pune. An animated knowledge graph connects five projects to their tools. Decorative signals show connections, not live metrics. "+PROFILE["focus"], b,HERO_CSS)

CARD_CSS='''
.rank-a{animation:rankA 10s cubic-bezier(.65,0,.35,1) infinite}.rank-b{animation:rankB 10s cubic-bezier(.65,0,.35,1) infinite}.rank-c{animation:rankC 10s cubic-bezier(.65,0,.35,1) infinite}
@keyframes rankA{0%,16%,90%,100%{transform:translateY(0)}35%,72%{transform:translateY(22px)}}
@keyframes rankB{0%,16%,90%,100%{transform:translateY(0)}35%,72%{transform:translateY(22px)}}
@keyframes rankC{0%,16%,90%,100%{transform:translateY(0)}35%,72%{transform:translateY(-44px)}}
.scan{animation:scan 6s cubic-bezier(.65,0,.35,1) infinite alternate}.lesion{transform-box:fill-box;transform-origin:center;animation:lesion 5s ease-in-out infinite}
@keyframes scan{to{transform:translateY(77px)}}@keyframes lesion{50%{transform:scale(1.22);opacity:.45}}
.route{stroke-dasharray:300;stroke-dashoffset:300;animation:route 8s cubic-bezier(.65,0,.35,1) infinite}
@keyframes route{0%,10%,100%{stroke-dashoffset:300}65%,88%{stroke-dashoffset:0}}
.stage{animation:stage 6s cubic-bezier(.65,0,.35,1) infinite;opacity:.35}
@keyframes stage{0%,100%{opacity:.35}12%,26%{opacity:1}}
.queue-a{animation:queueA 9s cubic-bezier(.65,0,.35,1) infinite}.queue-b{animation:queueB 9s cubic-bezier(.65,0,.35,1) infinite}.queue-c{animation:queueC 9s cubic-bezier(.65,0,.35,1) infinite}
@keyframes queueA{0%,15%,93%,100%{transform:translateY(0)}38%,73%{transform:translateY(44px)}}
@keyframes queueB{0%,15%,93%,100%{transform:translateY(0)}38%,73%{transform:translateY(-22px)}}
@keyframes queueC{0%,15%,93%,100%{transform:translateY(0)}38%,73%{transform:translateY(-22px)}}
@media(prefers-reduced-motion:reduce){.route{stroke-dashoffset:0}.stage{opacity:1}}
'''

def card_art(slug,w):
    if slug=="DMA":
        b=text(0,0,"RECALL / RANKED MEMORY",9,"mono dim")
        for i in range(3):
            b+=f'<rect x="0" y="{14+i*22}" width="{w}" height="13" rx="3" fill="var(--line)"/>'
        for i,(f,label,cls) in enumerate([("dim","procedural","rank-a"),("fg","episodic","rank-b"),("ac","semantic","rank-c")]):
            b+=f'<g class="{cls}"><rect x="0" y="{14+i*22}" width="{w*(.42+i*.18):.1f}" height="13" rx="3" fill="var(--{f})"/></g>'
        b+=text(w,95,"typed · scoped · explainable",9,"mono dim",text_anchor="end")
        return b
    if slug=="Neurovision-AI":
        return f'''<g transform="translate({w/2-60} -3)"><path d="M60 6 C19 4 14 33 19 54 C21 80 44 96 60 91 C78 98 100 77 102 53 C108 27 89 4 60 6Z" class="line" stroke-width="1.5"/>
<path d="M60 13V85 M45 20Q20 36 38 53T45 80 M75 20Q99 36 82 53T75 80" class="line"/>
<path d="M48 34Q60 45 72 34 M45 65Q60 54 75 65" class="line"/>
<path d="M73 34Q87 31 83 46Q73 54 68 45Z" fill="var(--ac)" opacity=".7" class="lesion"/>
<path d="M8 10H112" class="signal scan" stroke-width="1.4"/></g>'''
    if slug=="GeoReasoner":
        path=f'M12 75 C50 75 48 25 90 32 S{w-70} 76 {w-12} 14'
        b='<path d="M0 12H260 M0 44H260 M0 76H260 M25 0V95 M75 0V95 M125 0V95 M175 0V95 M225 0V95" class="line" opacity=".6"/>'
        b+=f'<path d="{path}" stroke="var(--dim)" fill="none"/>'
        b+=f'<path d="{path}" class="signal route" stroke-width="2" pathLength="300"/>'
        b+=pulse_path(path,0,8,3,"fg")
        b+=f'<circle cx="12" cy="75" r="4" fill="var(--fg)"/><circle cx="{w-12}" cy="14" r="9" fill="var(--card)" stroke="var(--ac)"/><path d="M{w-16} 14H{w-8} M{w-12} 10V18" stroke="var(--ac)"/>'
        return b
    if slug=="Nitivayu-beta":
        b=f'<path d="M12 40H{w-12}" class="line"/>'
        for i,label in enumerate(("intake","triage","route","SLA")):
            x=14+i*(w-28)/3
            b+=f'<g class="stage" style="animation-delay:{i*1.5}s"><circle cx="{x}" cy="40" r="8" fill="var(--card)" stroke="var(--ac)" stroke-width="1.5"/><circle cx="{x}" cy="40" r="2" fill="var(--ac)"/></g>'
            b+=text(x,70,label,9,"mono dim",text_anchor="middle")
        return b+text(w,95,"human review / durable state",8.5,"mono dim",text_anchor="end")
    b=text(0,0,"URGENCY + WAITING TIME",9,"mono dim")
    for i in range(3):
        b+=f'<rect x="0" y="{14+i*22}" width="{w}" height="14" rx="3" fill="var(--line)"/>'
    for i,(label,cls,f) in enumerate([("routine","queue-a","dim"),("priority","queue-c","fg"),("urgent","queue-b","ac")]):
        # Urgent moves to row one; routine and priority each shift down one row.
        cls="queue-urgent" if i==2 else ("queue-routine" if i==0 else "queue-priority")
        y=14+i*22
        label_fill="fill:var(--onac)" if f=="ac" else "fill:var(--card)"
        b+=f'<g class="{cls}"><rect x="0" y="{y}" width="{w*(.45+i*.23)}" height="14" rx="3" fill="var(--{f})"/>{text(6,y+10,label,8,"mono",style=label_fill)}</g>'
    return b+text(w,95,"override / audit trail",9,"mono dim",text_anchor="end")

def card(theme,project,index):
    wide=project["slug"]=="DMA"
    w,h=(592,252) if wide else (288,288)
    # The top-row NeuroVision card matches the wide DMA card in rendered height.
    if project["slug"]=="Neurovision-AI":h=252
    b=f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" class="line"/>'
    b+=text(20,27,f"0{index} / {('MEMORY SERVICE' if wide else 'RESEARCH PROTOTYPE' if project.get('note') else 'APPLIED SYSTEM')}",9,"mono dim")
    b+=text(w-20,28,"↗",16,"accent",text_anchor="end")
    b+=text(20,58,project["name"],25 if wide else 21,font_weight="500",letter_spacing="-.5")
    b+=lines(project["problem"],73 if wide else 32,20,82,13,step=19)
    ay=111 if wide else 142
    if project["slug"]=="Neurovision-AI":ay=116
    b+=f'<g transform="translate(20 {ay})">'+card_art(project["slug"],w-40)+'</g>'
    if wide:
        b+=text(20,h-23,"PYTHON / FASTAPI / PYDANTIC / SQLITE / MCP / LANGGRAPH ADAPTER",9,"mono dim")
    else:
        stack=" / ".join(project["stack"]).upper()
        stack=stack.replace("POSTGRESQL/PGVECTOR","POSTGRESQL · PGVECTOR")
        b+=lines(stack,44,20,h-24 if project["slug"]=="Neurovision-AI" else h-31,8.8,"mono dim",14)
    return svg(theme,w,h,project["name"]+" — "+project["problem"],project["problem"]+" Stack: "+", ".join(project["stack"])+". Animation is illustrative, not measured data. "+project.get("note",""),b,CARD_CSS+'''
.queue-routine{animation:qRoutine 9s cubic-bezier(.65,0,.35,1) infinite}.queue-priority{animation:qPriority 9s cubic-bezier(.65,0,.35,1) infinite}.queue-urgent{animation:qUrgent 9s cubic-bezier(.65,0,.35,1) infinite}
@keyframes qRoutine{0%,15%,93%,100%{transform:translateY(0)}38%,73%{transform:translateY(22px)}}
@keyframes qPriority{0%,15%,93%,100%{transform:translateY(0)}38%,73%{transform:translateY(22px)}}
@keyframes qUrgent{0%,15%,93%,100%{transform:translateY(0)}38%,73%{transform:translateY(-44px)}}
@media(prefers-reduced-motion:reduce){.rank-a,.rank-b,.queue-routine,.queue-priority{transform:translateY(22px)}.rank-c,.queue-urgent{transform:translateY(-44px)}}
''',card=True)

def ticker(theme):
    names=["Python","FastAPI","PostgreSQL","PyTorch","MONAI","LangGraph","MCP","Temporal","Redis","Docker","React","Next.js"]
    widths=[len(n)*8.1+48 for n in names]; period=sum(widths)
    b='<defs><linearGradient id="fade"><stop stop-color="white" stop-opacity="0"/><stop offset=".07" stop-color="white"/><stop offset=".93" stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient><mask id="edges"><rect width="900" height="58" fill="url(#fade)"/></mask></defs>'
    b+='<path d="M0 .5H900M0 57.5H900" class="line"/><g mask="url(#edges)"><g class="ticker">'
    for repeat in range(2):
        x=repeat*period
        for name,width in zip(names,widths):
            b+=text(x+15,34,name,13,"mono")+text(x+width-10,34,"/",13,"mono accent")
            x+=width
    b+='</g></g>'
    return svg(theme,900,58,"Technology ticker","Python, FastAPI, PostgreSQL, PyTorch, MONAI, LangGraph, MCP, Temporal, Redis, Docker, React, Next.js. A slow 40-second seamless marquee.",b,f'.ticker{{animation:ticker 40s linear infinite}}@keyframes ticker{{to{{transform:translateX(-{period}px)}}}}')

def section(theme,n,label):
    b=text(3,27,n,10,"mono accent")+text(38,28,label,17,font_weight="500")+f'<path d="M290 22H897" class="line"/>'
    return svg(theme,900,46,label,"Section "+n+": "+label,b)

def stack(theme):
    groups=[("BACKEND / SYSTEMS",["Python","FastAPI","Express","PostgreSQL","SQLite","Temporal","Redis"]),
            ("ML / AI",["PyTorch","MONAI","Pydantic","LangGraph","MCP","XGBoost","SHAP","OR-Tools"]),
            ("TOOLS / INTERFACES",["Docker","GitHub Actions","React","Next.js","NetworkX","SimPy"])]
    b=''
    for i,(label,names) in enumerate(groups):
        y=22+i*89
        b+=text(20,y,label,10,"mono dim")
        x=20
        for name in names:
            width=len(name)*7+24
            b+=f'<rect x="{x}" y="{y+13}" width="{width}" height="28" rx="5" fill="var(--card)" stroke="var(--line)"/>'+text(x+12,y+31,name,11,"mono")
            x+=width+8
    return svg(theme,900,268,"Technology matrix grouped by domain","Backend and systems; ML and AI; tools and interfaces. Technologies are drawn from featured repository documentation.",b)

def research(theme):
    b='<rect x=".5" y=".5" width="899" height="149" rx="14" fill="var(--card)" stroke="var(--line)"/>'
    b+=text(22,28,"RESEARCH / AGENT MEMORY",10,"mono dim")
    b+=text(22,63,"DMA — paper metadata pending",23,font_weight="500",letter_spacing="-.4")
    b+=text(22,91,"Krishna Lokhande · Meet Shah",13)
    b+=text(22,122,"TODO / exact title · author order · status · arXiv URL",11,"mono dim")
    b+='<rect x="713" y="22" width="165" height="25" rx="12.5" fill="var(--bg)" stroke="var(--line)"/>'+text(795,39,"LINK PENDING",10,"mono accent",text_anchor="middle")
    return svg(theme,900,150,"DMA research — metadata pending","User-supplied authors: Krishna Lokhande and Meet Shah. Exact title, author order, publication status and arXiv URL require confirmation.",b)

def build():
    for theme in THEMES:
        write_asset(f"hero-{theme}.svg",hero(theme))
        write_asset(f"hero-mobile-{theme}.svg",hero(theme,True))
        for i,p in enumerate(PROFILE["projects"],1):write_asset(f"project-{p['slug'].lower()}-{theme}.svg",card(theme,p,i))
        write_asset(f"ticker-{theme}.svg",ticker(theme))
        write_asset(f"stack-{theme}.svg",stack(theme))
        write_asset(f"research-{theme}.svg",research(theme))
        write_asset(f"divider-{theme}.svg",svg(theme,900,12,"Section divider","A decorative horizontal rule.",'<path d="M0 6H900" class="line"/><path d="M0 6H28" class="signal"/>'))
        for n,label in [("01","Engineering specification"),("02","Featured systems"),("03","Under the hood"),("04","Technology"),("05","Activity / telemetry"),("06","Research")]:
            write_asset(f"section-{n}-{theme}.svg",section(theme,n,label))
    print("Original light/dark artwork generated.")

if __name__=="__main__":build()
