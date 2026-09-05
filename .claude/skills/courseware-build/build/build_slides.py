#!/usr/bin/env python3
"""Generate the Kubernetes for Beginners course slide deck (all-white Tertiary house style).

Design helpers are the same set used by the tertiary-course-slides skill that
produced the n8n reference deck (cover, section, content, two_col, cards3,
big_statement, step_slide, test_slide, brk). Content is driven entirely by
course_data.py + data_domainN.py so the deck stays 100% aligned with the LP,
LG and labs.
"""
import os, sys, copy, re
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.chart.data import ChartData, XyChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import course_data as C
from data_domain1 import DOMAIN1
from data_domain2 import DOMAIN2
from data_domain3 import DOMAIN3
from data_domain4 import DOMAIN4
from data_domain5 import DOMAIN5
ACTIVITIES = DOMAIN1 + DOMAIN2 + DOMAIN3 + DOMAIN4 + DOMAIN5

def _find_repo(start):
    """Locate the course repo (a dir containing both courseware/ and labs/).
    Env COURSE_REPO overrides. Keeps the build working wherever the skill lives."""
    env = os.environ.get("COURSE_REPO")
    if env and os.path.isdir(env):
        return env
    d = start
    for _ in range(8):
        d = os.path.dirname(d)
        if os.path.isdir(os.path.join(d, "courseware")) and os.path.isdir(os.path.join(d, "labs")):
            return d
    return os.path.dirname(os.path.dirname(HERE))
REPO = _find_repo(HERE)
ASSETS = os.path.join(os.path.dirname(HERE), "assets")   # co-located with the skill

# ---------------- palette (matches reference) ----------------
BLUE=RGBColor(0x1F,0x6F,0xEB); TEAL=RGBColor(0x10,0xB9,0x81); AMBER=RGBColor(0xF5,0x9E,0x0B)
INK=RGBColor(0x16,0x1B,0x26); GREY=RGBColor(0x5B,0x63,0x72); LIGHT=RGBColor(0xF5,0xF8,0xFC)
WHITE=RGBColor(0xFF,0xFF,0xFF); LINE=RGBColor(0xE2,0xE8,0xF0); VIOLET=RGBColor(0x7C,0x3A,0xED)

prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
SW,SH=prs.slide_width,prs.slide_height
BLANK=prs.slide_layouts[6]

def slide(): return prs.slides.add_slide(BLANK)
def rect(s,x,y,w,h,color,line=None):
    sp=s.shapes.add_shape(1,x,y,w,h); sp.fill.solid(); sp.fill.fore_color.rgb=color
    if line is None: sp.line.fill.background()
    else: sp.line.color.rgb=line; sp.line.width=Pt(1)
    sp.shadow.inherit=False; return sp
def oval(s,x,y,w,h,color):
    sp=s.shapes.add_shape(9,x,y,w,h); sp.fill.solid(); sp.fill.fore_color.rgb=color
    sp.line.fill.background(); sp.shadow.inherit=False; return sp
def txt(s,x,y,w,h,runs,align=PP_ALIGN.LEFT,anchor=MSO_ANCHOR.TOP,space=4):
    tb=s.shapes.add_textbox(x,y,w,h); tf=tb.text_frame; tf.word_wrap=True; tf.vertical_anchor=anchor
    for i,line in enumerate(runs):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.alignment=align; p.space_after=Pt(space)
        for t,sz,col,bold in line:
            r=p.add_run(); r.text=t; r.font.size=Pt(sz); r.font.bold=bold
            r.font.color.rgb=col; r.font.name="Arial"
    return tb
def bullets(s,x,y,w,h,items,size=18,color=INK,gap=10,mcolor=BLUE):
    tb=s.shapes.add_textbox(x,y,w,h); tf=tb.text_frame; tf.word_wrap=True
    for i,it in enumerate(items):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.space_after=Pt(gap)
        lvl=it[1] if isinstance(it,tuple) else 0
        text=it[0] if isinstance(it,tuple) else it
        r=p.add_run(); r.text=("•  " if lvl==0 else "–  ")+text
        r.font.size=Pt(size if lvl==0 else size-2); r.font.color.rgb=color if lvl==0 else GREY
        r.font.name="Arial"; r.font.bold=(lvl==0 and isinstance(it,tuple) and len(it)>2 and it[2])
    return tb

# ---------------- motion: restrained transitions + build animation ----------------
# House rule: ONE transition family for the whole deck (morph is unavailable in the
# OOXML PowerPoint 2010 transition set that python-pptx can emit, so we use a short
# push/fade pair). Content slides fade; section dividers push. Nothing else moves.
P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"

def _transition(s, kind="fade", speed="med"):
    """Attach a restrained slide transition. kind: fade | push | wipe."""
    sld = s._element
    for old in sld.findall(qn("p:transition")):
        sld.remove(old)
    tr = etree.SubElement(sld, qn("p:transition"))
    tr.set("spd", speed)
    tr.set("advClick", "1")
    if kind == "fade":
        etree.SubElement(tr, qn("p:fade"))
    elif kind == "push":
        el = etree.SubElement(tr, qn("p:push")); el.set("dir", "l")
    elif kind == "wipe":
        el = etree.SubElement(tr, qn("p:wipe")); el.set("dir", "r")
    # keep the transition last in the slide element (schema order)
    sld.append(tr)
    return tr

# Appear-on-click build for a list of shape ids — used ONLY on process maps so the
# trainer can reveal one stage at a time. No spins, no flying, no sound.
_TIMING = """<p:timing xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
 xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
<p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">
<p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq">
<p:childTnLst>{pars}</p:childTnLst></p:cTn>
<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>
</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>"""

_PAR = """<p:par><p:cTn id="{i0}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>
<p:childTnLst><p:par><p:cTn id="{i1}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>
<p:childTnLst><p:par><p:cTn id="{i2}" presetID="1" presetClass="entr" presetSubtype="0" fill="hold" nodeType="{nt}">
<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:set><p:cBhvr><p:cTn id="{i3}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>
<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>
</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>
<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{i4}" dur="400"/>
<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>
</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>"""

def _build_on_click(s, spids):
    """Fade each shape id in on click, in order. Used sparingly (process maps)."""
    if not spids:
        return
    pars, nid = [], 10
    for k, spid in enumerate(spids):
        pars.append(_PAR.format(i0=nid, i1=nid+1, i2=nid+2, i3=nid+3, i4=nid+4,
                                spid=spid, nt="clickEffect" if k == 0 else "afterEffect"))
        nid += 10
    sld = s._element
    for old in sld.findall(qn("p:timing")):
        sld.remove(old)
    sld.append(etree.fromstring(_TIMING.format(pars="".join(pars))))

def connector(s, x1, y1, x2, y2, color, width=Pt(2.0), arrow=True):
    """A REAL PowerPoint connector line (not a typed arrow glyph)."""
    cx, cy = min(x1, x2), min(y1, y2)
    cn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    cn.line.color.rgb = color; cn.line.width = width
    ln = cn.line._get_or_add_ln()
    if arrow:
        tail = etree.SubElement(ln, qn("a:tailEnd"))
        tail.set("type", "triangle"); tail.set("w", "med"); tail.set("len", "med")
    return cn

def chevron(s, x, y, w, h, color):
    """A staged chevron shape — the real CHEVRON autoshape, not a text glyph."""
    sp = s.shapes.add_shape(MSO_SHAPE.CHEVRON, x, y, w, h)
    sp.fill.solid(); sp.fill.fore_color.rgb = color
    sp.line.fill.background(); sp.shadow.inherit = False
    return sp

def roundrect(s, x, y, w, h, color, line=None, adj=0.10):
    sp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    sp.fill.solid(); sp.fill.fore_color.rgb = color
    if line is None: sp.line.fill.background()
    else: sp.line.color.rgb = line; sp.line.width = Pt(1.25)
    sp.shadow.inherit = False
    try: sp.adjustments[0] = adj
    except Exception: pass
    return sp

def diamond(s, x, y, w, h, color, line=None):
    sp = s.shapes.add_shape(MSO_SHAPE.DIAMOND, x, y, w, h)
    sp.fill.solid(); sp.fill.fore_color.rgb = color
    if line is None: sp.line.fill.background()
    else: sp.line.color.rgb = line; sp.line.width = Pt(1.25)
    sp.shadow.inherit = False
    return sp

def label_in(sp, text, size, color, bold=True):
    """Put centred text inside an autoshape."""
    tf = sp.text_frame; tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold
    r.font.color.rgb = color; r.font.name = "Arial"
    return sp

PAGE={"n":1}   # the cover is slide 1 and carries no number, so numbering starts at 2
def footer(s):
    PAGE["n"]+=1
    txt(s,Inches(0.4),Inches(7.05),Inches(7.5),Inches(0.35),
        [[(f"{C.SHORT_TITLE}  ·  {C.COURSE_CODE}",9,GREY,False)]])
    txt(s,Inches(5.0),Inches(7.05),Inches(3.3),Inches(0.35),
        [[("© 2026 Tertiary Infotech Academy Pte Ltd",9,GREY,False)]],align=PP_ALIGN.CENTER)
    txt(s,Inches(12.4),Inches(7.05),Inches(0.6),Inches(0.35),
        [[(str(PAGE["n"]),9,GREY,False)]],align=PP_ALIGN.RIGHT)
def _ellipsis(text,limit):
    """Truncate on a WORD boundary with an ellipsis — never slice mid-word."""
    t=" ".join(str(text).split())
    if len(t)<=limit: return t
    cut=t[:limit]
    sp=cut.rfind(" ")
    if sp>limit*0.55: cut=cut[:sp]
    return cut.rstrip(" ,.;:-—(") + "…"

def _short_cmd(cmd,limit=30):
    """Shorten a shell command for a caption. Paths/URLs have no spaces, so a
    word-boundary ellipsis cuts them mid-token — drop the runner prefix and keep the
    meaningful tail (the script/target) instead."""
    c=" ".join(str(cmd).split())
    for pre in ("uv run python ","uv run ","python3 ","python ","bash ","sh "):
        if c.startswith(pre): c=c[len(pre):]; break
    if len(c)<=limit: return c
    parts=c.split(" ")
    head=parts[0]
    rest=" ".join(parts[1:]).strip()
    if rest:
        # a URL argument → keep the verb and the host, drop the path
        m=re.match(r'https?://([^/\s]+)',rest)
        if m:
            for cand in (f"{head} {m.group(1)}/…", f"{head} {m.group(1)}"):
                if len(cand)<=limit: return cand
        # "git clone …/repo" — keep the verb plus the final path segment
        tail=rest.rstrip("/").split("/")[-1]
        cand=f"{head} …/{tail}" if "/" in rest else f"{head} {tail}"
        if len(cand)<=limit: return cand
        if len(head)+2<=limit: return _ellipsis(head,limit-2)+" …"
    if "/" in c:                   # a bare path → keep the last segment
        tail=c.rstrip("/").split("/")[-1]
        if len(tail)+2<=limit: return "…/"+tail
    return _ellipsis(c,limit)

def _fit_title(title,size=29):
    """Shrink long titles so they never wrap into the hairline rule below."""
    n=len(title)
    if n<=52: return size
    if n<=66: return 25
    if n<=82: return 22
    return 20

def head(s,title,kicker=None,kcolor=BLUE):
    rect(s,0,0,SW,SH,WHITE); rect(s,0,0,Inches(0.28),Inches(1.55),kcolor)
    if kicker: txt(s,Inches(0.85),Inches(0.5),Inches(11.6),Inches(0.4),[[(kicker,14,kcolor,True)]])
    txt(s,Inches(0.85),Inches(0.88),Inches(11.9),Inches(0.78),
        [[(title,_fit_title(title),INK,True)]],anchor=MSO_ANCHOR.MIDDLE)
    rect(s,Inches(0.85),Inches(1.7),Inches(11.63),Inches(0.02),LINE)
    return s
def _logo(name):
    p=os.path.join(ASSETS,name)
    return p if os.path.exists(p) else None

# ---------------- slide templates ----------------
def cover():
    s=slide(); rect(s,0,0,SW,SH,WHITE)
    rect(s,0,0,SW,Inches(0.22),BLUE); rect(s,0,Inches(7.28),SW,Inches(0.22),TEAL)
    org=_logo("tertiary-infotech-logo.png")
    if org: s.shapes.add_picture(org,Inches(0.85),Inches(0.7),height=Inches(1.05))
    # course badge (top-right) — Gemini Agent ADK badge, else text fallback
    badge=_logo("kubernetes-badge.png")
    if badge:
        s.shapes.add_picture(badge,Inches(10.35),Inches(0.6),width=Inches(2.2))
    else:
        rect(s,Inches(10.75),Inches(0.66),Inches(1.85),Inches(1.12),BLUE)
        txt(s,Inches(10.75),Inches(0.78),Inches(1.85),Inches(0.52),[[("K8s",22,WHITE,True)]],align=PP_ALIGN.CENTER)
        txt(s,Inches(10.75),Inches(1.32),Inches(1.85),Inches(0.4),[[("KUBERNETES",10,WHITE,True)]],align=PP_ALIGN.CENTER)
    txt(s,Inches(0.9),Inches(2.3),Inches(12),Inches(0.6),[[("COURSE SLIDES  ·  WSQ",16,BLUE,True)]])
    txt(s,Inches(0.9),Inches(2.85),Inches(12.0),Inches(1.9),[[(C.TITLE,40,INK,True)]])
    rect(s,Inches(0.92),Inches(4.75),Inches(2.4),Inches(0.06),TEAL)
    txt(s,Inches(0.9),Inches(5.05),Inches(12),Inches(1.4),
        [[(f"WSQ Course Code: {C.COURSE_CODE}",16,GREY,False)],
         [("Conducted by Tertiary Infotech Academy Pte Ltd  ·  UEN 201200696W",14,GREY,False)]],space=6)
    txt(s,Inches(0.9),Inches(6.5),Inches(12),Inches(0.4),[[(f"Version {C.VERSION}  ·  {C.VERSION_DATE}",12,GREY,False)]])
    txt(s,Inches(0.9),Inches(6.85),Inches(12),Inches(0.34),[[("© 2026 Tertiary Infotech Academy Pte Ltd. All rights reserved.  ·  www.tertiarycourses.com.sg",10,GREY,False)]])

def section(kicker,title,n,sub=""):
    s=slide(); rect(s,0,0,SW,SH,WHITE); rect(s,0,0,Inches(0.28),SH,BLUE)
    rect(s,Inches(0.85),Inches(2.5),Inches(0.14),Inches(2.0),TEAL)
    txt(s,Inches(1.25),Inches(2.55),Inches(11),Inches(0.6),[[(kicker,18,BLUE,True)]])
    txt(s,Inches(1.25),Inches(3.0),Inches(11.4),Inches(1.6),[[(title,40,INK,True)]])
    if sub: txt(s,Inches(1.27),Inches(4.55),Inches(11),Inches(0.8),[[(sub,16,GREY,False)]])
    txt(s,Inches(10.0),Inches(0.7),Inches(2.8),Inches(1.6),[[(n,72,RGBColor(0xE2,0xE8,0xF0),True)]],align=PP_ALIGN.RIGHT)
    footer(s)
def content(title,items,kicker=None,size=20):
    s=head(slide(),title,kicker); bullets(s,Inches(0.85),Inches(1.95),Inches(11.6),Inches(4.9),items,size=size); footer(s); return s
def two_col(title,left,right,kicker=None,lhead="",rhead=""):
    s=head(slide(),title,kicker)
    rect(s,Inches(0.85),Inches(1.95),Inches(5.7),Inches(4.7),LIGHT); rect(s,Inches(6.95),Inches(1.95),Inches(5.55),Inches(4.7),LIGHT)
    if lhead: txt(s,Inches(1.1),Inches(2.15),Inches(5.2),Inches(0.4),[[(lhead,16,BLUE,True)]])
    if rhead: txt(s,Inches(7.2),Inches(2.15),Inches(5.0),Inches(0.4),[[(rhead,16,TEAL,True)]])
    bullets(s,Inches(1.1),Inches(2.7),Inches(5.2),Inches(3.8),left,size=16)
    bullets(s,Inches(7.2),Inches(2.7),Inches(5.05),Inches(3.8),right,size=16,mcolor=TEAL); footer(s); return s
def cards3(title,cards,kicker):
    s=head(slide(),title,kicker); xs=[Inches(0.85),Inches(5.0),Inches(9.15)]
    for i,c in enumerate(cards[:3]):
        x=xs[i]; col=c[0]
        rect(s,x,Inches(1.95),Inches(3.65),Inches(4.7),LIGHT); rect(s,x,Inches(1.95),Inches(3.65),Inches(0.12),col)
        # Heading font steps down (and the bullet band moves down) so a long card
        # title cannot overlap the first bullet.
        hsz=19 if len(c[1])<=22 else (16 if len(c[1])<=32 else 14)
        hlines=1 if len(c[1])<=22 else 2
        hh=Inches(0.6) if hlines==1 else Inches(0.92)
        by=Inches(2.95) if hlines==1 else Inches(3.22)
        txt(s,x+Inches(0.25),Inches(2.2),Inches(3.2),hh,[[(c[1],hsz,col,True)]])
        bullets(s,x+Inches(0.25),by,Inches(3.2),Inches(6.55)-by,c[2],size=14,mcolor=col,gap=9)
    footer(s); return s
def big_statement(line1,line2,kicker,color=BLUE):
    s=slide(); rect(s,0,0,SW,SH,WHITE); rect(s,0,0,Inches(0.28),SH,color)
    txt(s,Inches(1.1),Inches(2.2),Inches(11),Inches(0.5),[[(kicker,16,color,True)]])
    txt(s,Inches(1.1),Inches(2.8),Inches(11.3),Inches(2.4),[[(line1,38,INK,True)]])
    if line2: txt(s,Inches(1.12),Inches(4.9),Inches(11),Inches(1.2),[[(line2,20,GREY,False)]])
    footer(s); return s
import math
PALETTE=[BLUE,TEAL,VIOLET,AMBER]
def tile_grid(title,items,kicker=None,cols=2,size=15,icons=None,accent=BLUE):
    """Grid of light panels, each with a coloured icon/number badge + text.
    items: list of strings (or (title,caption) tuples). Much richer than a bullet list."""
    s=head(slide(),title,kicker,kcolor=accent)
    n=len(items); rows=math.ceil(n/cols)
    X0=Inches(0.85); Y0=Inches(1.95); TOTW=Inches(11.63); AREAH=Inches(4.78)
    gx=Inches(0.3); gy=Inches(0.26)
    cw=int((TOTW-gx*(cols-1))/cols); ch=int((AREAH-gy*(rows-1))/rows)
    bd=Inches(0.6)
    for i,it in enumerate(items):
        r=i//cols; c=i%cols
        x=int(X0+(cw+gx)*c); y=int(Y0+(ch+gy)*r); col=PALETTE[i%len(PALETTE)]
        rect(s,x,y,cw,ch,LIGHT); rect(s,x,y,Inches(0.1),ch,col)
        oval(s,x+Inches(0.28),int(y+ch/2-bd/2),bd,bd,col)
        ic=icons[i] if icons else str(i+1)
        txt(s,x+Inches(0.28),int(y+ch/2-bd/2),bd,bd,[[(ic,19,WHITE,True)]],align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
        tx=x+Inches(1.08); tw=cw-Inches(1.32)
        if isinstance(it,tuple):
            # Auto-fit: estimate how many lines the caption needs in this tile and
            # step the font down so it cannot overrun the tile border.
            cap=it[1]; csz=size-2
            cpl=max(18,int(tw/Inches(1.0)*11))          # chars per line at csz
            avail=int(ch-Inches(0.2))
            while csz>8:
                lines=max(1,-(-len(cap)//cpl))+1        # +1 for the bold heading line
                if lines*Pt(csz*1.5) <= avail: break
                csz-=1; cpl=max(18,int(tw/Inches(1.0)*(11*(size-2)/max(csz,1))))
            txt(s,tx,int(y+Inches(0.14)),tw,avail,
                [[(it[0],size+2,INK,True)],[(cap,csz,GREY,False)]],anchor=MSO_ANCHOR.MIDDLE,space=3)
        else:
            txt(s,tx,int(y+Inches(0.1)),tw,int(ch-Inches(0.16)),[[(it,size,INK,False)]],anchor=MSO_ANCHOR.MIDDLE)
    footer(s); return s
def flow_h(title,steps,kicker=None,color=BLUE):
    """Horizontal numbered flow: coloured chips connected by chevrons."""
    s=head(slide(),title,kicker,kcolor=color)
    n=len(steps); X0=Inches(0.85); TOTW=Inches(11.63); gap=Inches(0.34)
    cw=int((TOTW-gap*(n-1))/n); y=Inches(2.55); ch=Inches(3.15); bd=Inches(0.82)
    for i,st in enumerate(steps):
        x=int(X0+(cw+gap)*i)
        rect(s,x,y,cw,ch,LIGHT); rect(s,x,y,cw,Inches(0.1),color)
        oval(s,int(x+cw/2-bd/2),int(y+Inches(0.42)),bd,bd,color)
        txt(s,int(x+cw/2-bd/2),int(y+Inches(0.42)),bd,bd,[[(str(i+1),30,WHITE,True)]],align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
        txt(s,x+Inches(0.16),int(y+Inches(1.55)),cw-Inches(0.32),int(ch-Inches(1.7)),[[(st,14,INK,False)]],align=PP_ALIGN.CENTER)
        if i<n-1:
            txt(s,int(x+cw-Inches(0.04)),int(y+ch/2-Inches(0.3)),int(gap+Inches(0.08)),Inches(0.6),
                [[("▶",15,color,True)]],align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
    footer(s); return s
def process_map(title,stages,kicker=None,color=BLUE,synthesis=None,animate=True):
    """STAGED PROCESS MAP — real rounded-rect stages joined by real connectors with
    arrowheads, each stage numbered, optional synthesis band. stages: list of
    (label, detail). This replaces flow_h wherever a genuine process is taught."""
    s=head(slide(),title,kicker,kcolor=color)
    n=len(stages); X0=Inches(0.85); TOTW=Inches(11.63)
    gap=Inches(0.42); cw=int((TOTW-gap*(n-1))/n)
    y=Inches(2.35); ch=Inches(2.35) if synthesis else Inches(3.0)
    spids=[]
    for i,st in enumerate(stages):
        lbl,detail=(st if isinstance(st,tuple) else (st,""))
        x=int(X0+(cw+gap)*i)
        box=roundrect(s,x,y,cw,ch,LIGHT,line=LINE)
        rect(s,x,y,cw,Inches(0.11),color)
        bd=Inches(0.62)
        oval(s,int(x+cw/2-bd/2),int(y+Inches(0.34)),bd,bd,color)
        txt(s,int(x+cw/2-bd/2),int(y+Inches(0.34)),bd,bd,[[(str(i+1),24,WHITE,True)]],
            align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
        # label sits in its own fixed band; the caption gets a single line beneath it
        lbl=_ellipsis(lbl,44)
        lsz=13 if len(lbl)<=28 else (12 if len(lbl)<=38 else 11)
        txt(s,x+Inches(0.14),int(y+Inches(1.02)),cw-Inches(0.28),Inches(0.82),
            [[(lbl,lsz,INK,True)]],align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE,space=0)
        if detail:
            # TWO-line caption band, anchored to the card bottom. Sized so the longest
            # real caption renders in full rather than being clipped mid-sentence.
            det=_ellipsis(detail,52)
            dsz=9 if len(det)<=34 else 8
            txt(s,x+Inches(0.08),int(y+ch-Inches(0.86)),cw-Inches(0.16),Inches(0.74),
                [[(det,dsz,GREY,False)]],align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE,space=0)
        spids.append(box.shape_id)
        if i<n-1:   # REAL connector in the gap, with an arrowhead
            cy=int(y+ch/2)
            cn=connector(s,int(x+cw+Inches(0.06)),cy,int(x+cw+gap-Inches(0.06)),cy,color)
            spids.append(cn.shape_id)
    if synthesis:
        by=int(y+ch+Inches(0.34))
        rect(s,Inches(0.85),by,Inches(11.63),Inches(1.15),LIGHT)
        rect(s,Inches(0.85),by,Inches(0.11),Inches(1.15),color)
        txt(s,Inches(1.15),int(by+Inches(0.12)),Inches(11.1),Inches(0.32),
            [[(synthesis[0].upper(),11,color,True)]])
        txt(s,Inches(1.15),int(by+Inches(0.46)),Inches(11.1),Inches(0.62),
            [[(synthesis[1],13,INK,False)]])
    if animate: _build_on_click(s,spids)
    footer(s); return s

def decision_map(title,question,yes,no,kicker=None,color=VIOLET,note=None):
    """A real decision diamond with two branches drawn as connectors — used for
    'which pattern do I choose' teaching moments."""
    s=head(slide(),title,kicker,kcolor=color)
    # a diamond's usable text area is ~50% of its box — size generously or text spills
    # past the facets. 4.6 x 2.7 fits 2-3 short lines at 12pt.
    dx,dy,dw,dh=Inches(0.85),Inches(2.75),Inches(4.6),Inches(2.7)
    d=diamond(s,dx,dy,dw,dh,color); label_in(d,question,12,WHITE)
    bx=Inches(6.1); bw=Inches(6.35); bh=Inches(1.5)
    ys=[Inches(2.15),Inches(4.35)]
    for (hdr,items),by,col in zip([yes,no],ys,[TEAL,AMBER]):
        b=roundrect(s,bx,by,bw,bh,LIGHT,line=LINE)
        rect(s,bx,by,Inches(0.11),bh,col)
        txt(s,bx+Inches(0.3),int(by+Inches(0.16)),bw-Inches(0.55),Inches(0.4),[[(hdr,15,col,True)]])
        txt(s,bx+Inches(0.3),int(by+Inches(0.6)),bw-Inches(0.55),Inches(0.82),[[(items,12,INK,False)]])
        connector(s,int(dx+dw),int(dy+dh/2),bx,int(by+bh/2),col)
    if note:
        rect(s,Inches(0.85),Inches(6.15),Inches(11.63),Inches(0.72),LIGHT)
        txt(s,Inches(1.15),Inches(6.28),Inches(11.1),Inches(0.5),[[(note,12,GREY,False)]])
    footer(s); return s

def compare_table(title,headers,rows,kicker=None,accent=BLUE,note=None):
    """A real comparison matrix — the substantive alternative to two bullet columns."""
    s=head(slide(),title,kicker,kcolor=accent)
    X0=Inches(0.85); TOTW=Inches(11.63); ncol=len(headers)
    first=int(TOTW*0.26); rest=int((TOTW-first)/(ncol-1))
    widths=[first]+[rest]*(ncol-1)
    y=Inches(1.95); hh=Inches(0.52)
    x=X0
    for i,h in enumerate(headers):
        col=accent if i==0 else PALETTE[(i-1)%len(PALETTE)]
        rect(s,x,y,widths[i],hh,col)
        txt(s,x+Inches(0.14),y,widths[i]-Inches(0.28),hh,[[(h,13,WHITE,True)]],anchor=MSO_ANCHOR.MIDDLE)
        x+=widths[i]
    # body must end above the note band AND the footer (7.05). Budget it explicitly.
    ry=int(y+hh)
    BOTTOM=Inches(6.88)-(Inches(1.24) if note else Emu(0))
    avail=BOTTOM-ry
    rh=int(min(Inches(0.78),avail/max(len(rows),1)))
    for r,row in enumerate(rows):
        x=X0
        for i,cell in enumerate(row):
            fill=LIGHT if r%2==0 else WHITE
            rect(s,x,ry,widths[i],rh,fill,line=LINE)
            bold=(i==0)
            txt(s,x+Inches(0.14),ry,widths[i]-Inches(0.28),rh,
                [[(cell,11.5,INK if bold else GREY,bold)]],anchor=MSO_ANCHOR.MIDDLE)
            x+=widths[i]
        ry+=rh
    if note:
        rect(s,X0,int(ry+Inches(0.22)),TOTW,Inches(0.92),LIGHT)
        rect(s,X0,int(ry+Inches(0.22)),Inches(0.11),Inches(0.92),accent)
        txt(s,X0+Inches(0.3),int(ry+Inches(0.34)),TOTW-Inches(0.6),Inches(0.66),
            [[("WHEN IT MATTERS  ",11,accent,True),(note,12,INK,False)]])
    footer(s); return s

def worked_example(title,intro,code,explain,kicker=None,accent=TEAL):
    """A worked example: the code on the left, the line-by-line reading on the right.
    This is what turns a decorative lab slide into a teaching slide."""
    s=head(slide(),title,kicker,kcolor=accent)
    txt(s,Inches(0.85),Inches(1.9),Inches(11.63),Inches(0.46),[[(intro,15,GREY,False)]])
    cx,cw=Inches(0.85),Inches(6.5)
    rect(s,cx,Inches(2.5),cw,Inches(4.15),RGBColor(0x0B,0x12,0x20))
    tb=s.shapes.add_textbox(cx+Inches(0.22),Inches(2.62),cw-Inches(0.44),Inches(3.9))
    tf=tb.text_frame; tf.word_wrap=True
    for i,ln in enumerate(code):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.space_after=Pt(2)
        r=p.add_run(); r.text=ln; r.font.size=Pt(11); r.font.name="Consolas"
        col=RGBColor(0x9C,0xDC,0xFE)
        st=ln.strip()
        if st.startswith("#"): col=RGBColor(0x6A,0x99,0x55)
        elif "=" in ln and not st.startswith(("def","class")): col=RGBColor(0xD4,0xD4,0xD4)
        if st.startswith(("def ","class ","from ","import ")): col=RGBColor(0xC5,0x86,0xC0)
        r.font.color.rgb=col
    ex,ew=Inches(7.65),Inches(4.83)
    for i,(lbl,body) in enumerate(explain[:4]):
        y=int(Inches(2.5)+(Inches(1.0)+Inches(0.05))*i)
        col=PALETTE[i%len(PALETTE)]
        rect(s,ex,y,ew,Inches(1.0),LIGHT); rect(s,ex,y,Inches(0.09),Inches(1.0),col)
        txt(s,ex+Inches(0.26),int(y+Inches(0.1)),ew-Inches(0.45),Inches(0.32),[[(lbl,12,col,True)]])
        txt(s,ex+Inches(0.26),int(y+Inches(0.42)),ew-Inches(0.45),Inches(0.52),[[(body,11,INK,False)]])
    footer(s); return s

def steps_slide(act_title,steps,kicker,accent=TEAL,part=None,start=1):
    """Substantive lab procedure: numbered steps WITH their commands, up to 5 per
    slide. Replaces the old one-sentence step slide."""
    s=head(slide(),act_title+(f" — {part}" if part else ""),kicker,kcolor=accent)
    y0=Inches(1.92); n=len(steps); gapy=Inches(0.1)
    AVAIL=Inches(4.92)          # 1.92 → 6.84, clear of the 7.05 footer
    rh=int(min(Inches(1.12),(AVAIL-gapy*(n-1))/max(n,1)))
    for i,(text,cmd) in enumerate(steps):
        y=int(y0+(rh+gapy)*i); col=PALETTE[i%len(PALETTE)]
        rect(s,Inches(0.85),y,Inches(11.63),rh,LIGHT); rect(s,Inches(0.85),y,Inches(0.09),rh,col)
        bd=Inches(0.4)
        oval(s,Inches(1.06),int(y+rh/2-bd/2),bd,bd,col)
        txt(s,Inches(1.06),int(y+rh/2-bd/2),bd,bd,[[(str(start+i),13,WHITE,True)]],
            align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
        if cmd:
            txt(s,Inches(1.62),int(y+Inches(0.08)),Inches(10.6),Inches(0.34),[[(text,12.5,INK,True)]])
            rect(s,Inches(1.62),int(y+Inches(0.44)),Inches(10.5),int(rh-Inches(0.54)),RGBColor(0x0B,0x12,0x20))
            one=cmd.split("\n")[0]
            if len(one)>96: one=one[:93]+"..."
            txt(s,Inches(1.78),int(y+Inches(0.44)),Inches(10.2),int(rh-Inches(0.54)),
                [[("$ "+one,10.5,RGBColor(0x9C,0xDC,0xFE),False)]],anchor=MSO_ANCHOR.MIDDLE)
        else:
            txt(s,Inches(1.62),y,Inches(10.6),rh,[[(text,12.5,INK,False)]],anchor=MSO_ANCHOR.MIDDLE)
    footer(s); return s

def chart_slide(title,categories,series,kicker=None,accent=BLUE,
                kind="bar",insight=None,number_format='0'):
    """NATIVE PowerPoint chart (fully editable, not a picture) + an insight band.
    kind: bar | column | line | pie | doughnut. series: list of (name, values)."""
    s=head(slide(),title,kicker,kcolor=accent)
    cd=ChartData(); cd.categories=categories
    for nm,vals in series: cd.add_series(nm,vals,number_format)
    ctype={"bar":XL_CHART_TYPE.BAR_CLUSTERED,"column":XL_CHART_TYPE.COLUMN_CLUSTERED,
           "line":XL_CHART_TYPE.LINE_MARKERS,"pie":XL_CHART_TYPE.PIE,
           "doughnut":XL_CHART_TYPE.DOUGHNUT}.get(kind,XL_CHART_TYPE.COLUMN_CLUSTERED)
    ch_h=Inches(3.55) if insight else Inches(4.75)
    gf=s.shapes.add_chart(ctype,Inches(0.85),Inches(1.95),Inches(11.63),ch_h,cd)
    ch=gf.chart
    ch.has_title=False
    ch.font.size=Pt(12); ch.font.name="Arial"; ch.font.color.rgb=INK
    if kind in ("pie","doughnut") or len(series)>1:
        ch.has_legend=True; ch.legend.position=XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout=False; ch.legend.font.size=Pt(11)
    else:
        ch.has_legend=False
    # house palette per point (pie/doughnut) or per series (bar/column/line)
    try:
        if kind in ("pie","doughnut"):
            pts=ch.plots[0]
            for i,pt in enumerate(pts.points):
                pt.format.fill.solid()
                pt.format.fill.fore_color.rgb=PALETTE[i%len(PALETTE)]
        else:
            for i,sr in enumerate(ch.series):
                col=PALETTE[i%len(PALETTE)]
                if kind=="line":
                    sr.format.line.color.rgb=col; sr.format.line.width=Pt(2.5)
                else:
                    sr.format.fill.solid(); sr.format.fill.fore_color.rgb=col
    except Exception:
        pass
    try:
        pl=ch.plots[0]; pl.has_data_labels=True
        dl=pl.data_labels; dl.font.size=Pt(10); dl.font.color.rgb=INK
        dl.number_format=number_format; dl.number_format_is_linked=False
        if kind in ("pie","doughnut"): dl.position=XL_LABEL_POSITION.OUTSIDE_END
    except Exception:
        pass
    if insight:
        by=Inches(5.72)
        rect(s,Inches(0.85),by,Inches(11.63),Inches(1.1),LIGHT)
        rect(s,Inches(0.85),by,Inches(0.11),Inches(1.1),accent)
        txt(s,Inches(1.15),int(by+Inches(0.12)),Inches(11.1),Inches(0.3),
            [[("WHAT THE DATA SHOWS",11,accent,True)]])
        txt(s,Inches(1.15),int(by+Inches(0.44)),Inches(11.1),Inches(0.6),
            [[(insight,12,INK,False)]])
    footer(s); return s

def trainer_slide(kicker,name,role,rows,initials,accent=BLUE):
    """Profile-card layout: avatar badge + name/role panel on the left, labelled
    info tiles on the right. rows: list of (LABEL, value); blank value → fill-in line."""
    s=head(slide(),"About the Trainer",kicker,kcolor=accent)
    lx=Inches(0.85); lw=Inches(3.65)
    rect(s,lx,Inches(1.95),lw,Inches(4.7),LIGHT); rect(s,lx,Inches(1.95),lw,Inches(0.12),accent)
    bd=Inches(1.7); ax=int(lx+(lw-bd)/2)
    oval(s,ax,Inches(2.5),bd,bd,accent)
    txt(s,ax,Inches(2.5),bd,bd,[[(initials,44,WHITE,True)]],align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
    txt(s,lx+Inches(0.15),Inches(4.55),lw-Inches(0.3),Inches(0.6),[[(name,21,INK,True)]],align=PP_ALIGN.CENTER)
    txt(s,lx+Inches(0.15),Inches(5.2),lw-Inches(0.3),Inches(1.2),[[(role,13,GREY,False)]],align=PP_ALIGN.CENTER)
    rx=Inches(4.9); rw=Inches(7.6); ry=Inches(1.95); rh=Inches(4.7)
    n=len(rows); gy=Inches(0.2); th=int((rh-gy*(n-1))/n)
    for i,(label,val) in enumerate(rows):
        y=int(ry+(th+gy)*i); col=PALETTE[i%len(PALETTE)]
        rect(s,rx,y,rw,th,LIGHT); rect(s,rx,y,Inches(0.1),th,col)
        vruns=[(val,14,INK,False)] if val else [("____________________________________________",13,LINE,False)]
        txt(s,rx+Inches(0.32),y,rw-Inches(0.6),th,
            [[(label.upper(),11,col,True)],vruns],anchor=MSO_ANCHOR.MIDDLE,space=3)
    footer(s); return s
def activity_overview(tag,title,desc,build,services,kicker,objective=None,test=None):
    """Lab briefing — now a full teaching slide: the tag chip, the description, and a
    3-tile band covering objective / deliverable / toolchain, plus the success test."""
    s=head(slide(),title,kicker,kcolor=TEAL)
    rect(s,Inches(0.85),Inches(1.88),Inches(1.7),Inches(0.46),TEAL)
    txt(s,Inches(0.85),Inches(1.88),Inches(1.7),Inches(0.46),[[(tag,15,WHITE,True)]],
        align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
    if objective:
        txt(s,Inches(2.72),Inches(1.88),Inches(9.7),Inches(0.46),
            [[(objective,12,GREY,False)]],anchor=MSO_ANCHOR.MIDDLE)
    txt(s,Inches(0.85),Inches(2.5),Inches(11.63),Inches(1.15),[[(desc,17,INK,False)]])
    tiles=[(BLUE,"YOU'LL BUILD",build),(TEAL,"TOOLCHAIN",services),
           (VIOLET,"DONE WHEN",test or "The lab runs end to end without error.")]
    tw=Inches(3.71); xs=[Inches(0.85),Inches(4.81),Inches(8.77)]
    for (col,lbl,body),x in zip(tiles,xs):
        rect(s,x,Inches(3.8),tw,Inches(2.05),LIGHT); rect(s,x,Inches(3.8),tw,Inches(0.1),col)
        txt(s,x+Inches(0.24),Inches(3.98),tw-Inches(0.45),Inches(0.34),[[(lbl,11,col,True)]])
        bsz=12
        while bsz>7 and (-(-len(body)//48))*Pt(bsz*1.45) > Inches(1.4): bsz-=1
        txt(s,x+Inches(0.24),Inches(4.34),tw-Inches(0.45),Inches(1.4),[[(body,bsz,INK,False)]])
    footer(s); return s
def step_slide(kicker,act_title,n,total,text,cmd=""):
    s=head(slide(),act_title,kicker,TEAL)
    oval(s,Inches(0.85),Inches(2.5),Inches(1.4),Inches(1.4),TEAL)
    txt(s,Inches(0.85),Inches(2.74),Inches(1.4),Inches(0.9),[[(str(n),38,WHITE,True)]],align=PP_ALIGN.CENTER)
    txt(s,Inches(0.95),Inches(1.95),Inches(11),Inches(0.4),[[(f"STEP {n} OF {total}",13,GREY,True)]])
    txt(s,Inches(2.55),Inches(2.4),Inches(10.1),Inches(1.3),[[(text,23,INK,False)]],anchor=MSO_ANCHOR.MIDDLE)
    if cmd:
        rect(s,Inches(2.55),Inches(4.15),Inches(10.1),Inches(0.95),RGBColor(0x0B,0x12,0x20))
        txt(s,Inches(2.8),Inches(4.28),Inches(9.7),Inches(0.7),[[("$ "+cmd,13,RGBColor(0x9C,0xDC,0xFE),False)]],anchor=MSO_ANCHOR.MIDDLE)
    footer(s); return s
def test_slide(act_title,text,kicker,troubleshoot=None):
    """Verification slide — the success criterion PLUS a troubleshooting band, so it
    teaches diagnosis rather than stating one sentence."""
    s=head(slide(),act_title,kicker,TEAL)
    GREEN=RGBColor(0x12,0x7A,0x3E)
    rect(s,Inches(0.85),Inches(1.95),Inches(11.63),Inches(2.15),RGBColor(0xE8,0xF7,0xEE))
    rect(s,Inches(0.85),Inches(1.95),Inches(0.11),Inches(2.15),GREEN)
    txt(s,Inches(1.2),Inches(2.12),Inches(11),Inches(0.44),[[("✅  Expected result",17,GREEN,True)]])
    txt(s,Inches(1.2),Inches(2.62),Inches(11.0),Inches(1.35),[[(text,15,INK,False)]])
    # Generic Kubernetes triage — correct for every lab in this course. A lab may
    # override it by passing troubleshoot=[...]; the fallback must never carry
    # content from another course.
    tb=troubleshoot or [
        ("Pod stuck in Pending","No node can satisfy it. Read the FailedScheduling event: kubectl describe pod <pod> -n kcna-lab."),
        ("ImagePullBackOff","The image name or tag is wrong, or it was never side-loaded: minikube image load <image>."),
        ("CrashLoopBackOff","The container starts then exits. Read why: kubectl logs <pod> -n kcna-lab --previous."),
    ]
    txt(s,Inches(0.85),Inches(4.32),Inches(11.63),Inches(0.34),
        [[("IF IT DOESN'T WORK",11,AMBER,True)]])
    tw=Inches(3.71); xs=[Inches(0.85),Inches(4.81),Inches(8.77)]
    for i,(sym,fix) in enumerate(tb[:3]):
        x=xs[i]
        rect(s,x,Inches(4.7),tw,Inches(1.72),LIGHT); rect(s,x,Inches(4.7),tw,Inches(0.09),AMBER)
        txt(s,x+Inches(0.24),Inches(4.87),tw-Inches(0.45),Inches(0.36),[[(sym,12.5,INK,True)]])
        txt(s,x+Inches(0.24),Inches(5.26),tw-Inches(0.45),Inches(1.05),[[(fix,11,GREY,False)]])
    footer(s); return s
def brk(kind,dur,color=AMBER):
    s=slide(); rect(s,0,0,SW,SH,WHITE)
    rect(s,0,0,SW,Inches(0.22),color); rect(s,0,Inches(7.28),SW,Inches(0.22),color)
    rect(s,Inches(5.4),Inches(2.35),Inches(2.53),Inches(0.1),color)
    txt(s,0,Inches(2.75),SW,Inches(1.2),[[(kind,48,INK,True)]],align=PP_ALIGN.CENTER)
    txt(s,0,Inches(4.05),SW,Inches(0.8),[[(dur,22,color,True)]],align=PP_ALIGN.CENTER); PAGE["n"]+=1

# ============================================================ BUILD
cover()

# ---------------- ADMIN ----------------
section("COURSE ADMINISTRATION","Welcome & Housekeeping","")
tile_grid("Digital Attendance (Mandatory)",[
 ("Three times a day","Take the AM, PM and Assessment digital attendance — mandatory for every WSQ-funded course."),
 ("Trainer shows the QR","The trainer or administrator displays the digital attendance QR code from the SSG portal."),
 ("Scan and submit","Scan the QR code with your mobile phone camera and submit your attendance."),
 ("75% minimum","A minimum of 75% attendance is required to be eligible for assessment and funding.")],
 kicker="TRAQOM · SSG DIGITAL ATTENDANCE",cols=2,size=15)
trainer_slide("YOUR TRAINER · GENERAL","Your Trainer","General Trainer template —\nto be completed by the trainer",
 [("Name",""),("Title / Designation",""),("Qualifications",""),
  ("Areas of expertise",""),("Training & industry experience",""),("Contact","")],
 initials="?",accent=GREY)
trainer_slide("YOUR TRAINER",C.TRAINER,"Principal Trainer\nTertiary Infotech Academy Pte Ltd",
 [("Role","Principal Trainer, Tertiary Infotech Academy Pte Ltd"),
  ("Expertise","Cloud native architecture, Kubernetes, containers, DevOps and cloud solution architecture."),
  ("Certifications","AWS Certified Solutions Architect, SysOps Administrator, Cloud Practitioner; ACTA / DACE certified."),
  ("Delivers","WSQ courses on Kubernetes, cloud architecture, DevOps, data science and applied AI."),
  ("Founder","Founder and lead instructor at Tertiary Infotech / Tertiary Courses.")],
 initials="AA",accent=BLUE)
tile_grid("Let's Know Each Other",[
 ("Who you are","Your name, your organisation and your role."),
 ("Your background","Your experience with Linux, containers or Docker, if any."),
 ("Kubernetes at work","Whether your organisation already runs Kubernetes — and who operates it."),
 ("Your goal","What you would like to deploy or operate on Kubernetes after this course.")],
 kicker="ICE-BREAKER",cols=2,size=15)
tile_grid("Ground Rules",[
 "Set your mobile phone to silent mode.","Participate actively — no question is too small.",
 "Mutual respect: agree to disagree.","One conversation at a time.",
 "Be punctual; return from breaks on time.","75% attendance is required."],
 kicker="HOUSEKEEPING",cols=2,size=15)
tile_grid("Download Your Course Material",[
 ("1 · Go to the LMS portal","Open https://lms-tms.tertiaryinfotech.com in your browser."),
 ("2 · Log in","Sign in with the account e-mail you used to register for this course."),
 ("3 · Open this course","Select 'Kubernetes for Beginners' (TGS-2025053174)."),
 ("4 · Download","Download the Trainer Slides, Learner Guide and Lesson Plan (PDF)."),
 ("5 · Get the labs","Clone the lab repository from GitHub — the link is on the course page."),
 ("6 · Keep them open","You may use these materials during the open-book assessment.")],
 kicker="LMS / TMS  ·  lms-tms.tertiaryinfotech.com",cols=2,size=14)
tile_grid("Skills Framework Alignment",[
 ("TSC Title", C.TSC_TITLE),
 ("TSC Code", C.TSC_CODE),
 ("K2 / K3", "Components of solution architecture; objectives of solution architecture."),
 ("K1 / K5", "Process for developing proof of concepts; tools and techniques for architecture modelling."),
 ("K6 / K4", "Technical blueprint design and construction; steps for developing solution architecture."),
 ("K7 · A1–A6", "Interactions among IT components; develop, blueprint, demonstrate and review solutions.")],
 kicker="SKILLS FRAMEWORK  ·  TSC",cols=2,size=14,accent=VIOLET)
cards3("Lesson Plan — 3 Days, 8 Hours per Day",[
 (BLUE,"Day 1 — Fundamentals",[
   "Digital attendance (AM) · introductions · learning outcomes",
   "Topic 1: Kubernetes Fundamentals and Architecture",
   "Labs 1–2 · cluster, architecture and the API",
   "Labs 3–4 · workloads and scheduling"]),
 (TEAL,"Day 2 — Orchestration",[
   "Topic 2: Container Orchestration and Operations",
   "Labs 5–6 · images, Services and Ingress",
   "Labs 7–8 · security and storage",
   "Topic 3 begins · Lab 9 autoscaling"]),
 (VIOLET,"Day 3 — Delivery & Assessment",[
   "Topic 3: Labs 10–11 · resilience and standards",
   "Topic 4: Labs 12–13 · Prometheus and golden signals",
   "Topic 5: Labs 14–16 · delivery and GitOps",
   "Briefing · TRAQOM · WA (1 hr) + PP (1 hr)"])],
 kicker="SCHEDULE")
tile_grid("Learning Outcomes",[
 ("LO1 · Kubernetes proof of concept","Develop an architectural proof of concept for Kubernetes architecture and components."),
 ("LO2 · Solution architecture","Develop solution architecture by applying container orchestration tools, techniques and system modelling methods."),
 ("LO3 · Technical blueprint","Identify technical requirements and prepare a technical blueprint for Cloud Native Architecture."),
 ("LO4 · Observability","Demonstrate how Cloud Native Observability solutions and components address a specific business problem."),
 ("LO5 · System reviews","Implement system reviews to monitor solution status and adapt according to Cloud Native frameworks.")],
 kicker="WHAT YOU'LL ACHIEVE",cols=1,size=14)
tile_grid("Course Outline",[
 ("Topic 1 — Kubernetes Fundamentals and Architecture","Resources · architecture · the API · containers · scheduling. (46% of the KCNA exam)"),
 ("Topic 2 — Container Orchestration and Kubernetes Operations","Orchestration · runtime · security · networking · service mesh · storage. (22%)"),
 ("Topic 3 — Cloud Native Architecture and Scalability","Autoscaling · serverless · community & governance · roles · open standards. (16%)"),
 ("Topic 4 — Kubernetes Monitoring and Observability","Telemetry & observability · Prometheus · cost management. (8%)"),
 ("Topic 5 — Kubernetes Application Deployment and Management","Application delivery · GitOps · CI/CD. (8%)")],
 kicker="FIVE TOPICS  ·  16 HANDS-ON LABS",cols=1,size=14)
tile_grid("Briefing for Assessment",[
 ("Do · Clear your desk","Place phones and other materials under the table or on the floor."),
 ("Don't · No recording","No photos or recording of assessment scripts."),
 ("Don't · No discussion","Work individually — no discussion during the assessment."),
 ("Do · Black or blue pen","Use a black or blue pen for hard-copy assessments."),
 ("Don't · No correction fluid","No liquid paper or correction tape may be used."),
 ("Do · Stop on time","Scripts are collected when time is up.")],
 kicker="BEFORE YOU START",cols=2,size=14,accent=AMBER)
tile_grid("Assessment",[
 ("Written Assessment (WA)","Short-Answer Questions (SAQ) · 1 hour · open book. Tests the underpinning Kubernetes knowledge taught in the slides."),
 ("Practical Performance (PP)","Hands-on Kubernetes tasks · 1 hour · open book. Tests the ability you built in the 16 labs."),
 ("Open book","You may use the course slides, the Learner Guide and approved materials only."),
 ("Eligibility","A minimum of 75% attendance is required to be eligible for assessment and funding."),
 ("Result","You are assessed as Competent (C) or Not Yet Competent (NYC) on each instrument."),
 ("Appeals","An appeal process is available if you wish to contest an assessment outcome.")],
 kicker="FINAL ASSESSMENT",cols=2,size=14)
process_map("Assessment Flow",[
 ("TRAQOM survey","Scan the QR code on the LMS"),
 ("Digital attendance","Scan the SSG assessment QR"),
 ("Sit WA then PP","Open book · 1 hour each"),
 ("Submit on the LMS","Upload your completed answers"),
 ("Sign the record","Sign the Assessment Summary Record")],
 kicker="ON ASSESSMENT DAY",color=BLUE,
 synthesis=("REMEMBER","All five steps are mandatory for WSQ funding — missing the digital attendance or the TRAQOM survey can invalidate your claim."))
tile_grid("Practice Exam",[
 ("Practice before you sit","Attempt the practice questions at https://exams.tertiaryinfotech.com before the assessment."),
 ("Same style of question","The practice questions mirror the short-answer style of the Written Assessment."),
 ("Immediate feedback","Review your answers to find the topics that still need revision."),
 ("Retake freely","Repeat the practice exam as many times as you wish — it does not count towards your result."),
 ("Covers all five topics","Questions are drawn across Topics 1–5 in the same weighting as the KCNA exam."),
 ("Then sit the real thing","Use it as your final check before the WA and PP.")],
 kicker="PRACTICE EXAM  ·  exams.tertiaryinfotech.com",cols=2,size=14,accent=VIOLET)
tile_grid("Criteria for Funding",[
 ("Attendance","A minimum attendance rate of 75%, based on the SSG Digital Attendance record."),
 ("Assessment","Complete both assessment components and be assessed as 'Competent'."),
 ("Digital attendance","Scan the SSG QR code for AM, PM and Assessment on every training day."),
 ("TRAQOM survey","Complete the mandatory TRAQOM course feedback survey on the LMS.")],
 kicker="WSQ FUNDING",cols=2,size=15,accent=AMBER)
tile_grid("Set Up Before We Start",[
 ("Docker Desktop","Install Docker Desktop (or Docker Engine on Linux) — it builds the images in Topic 2."),
 ("minikube","Install minikube to run the local single-node Kubernetes cluster used by every lab."),
 ("kubectl","Install the kubectl CLI — this is how you talk to the Kubernetes API all course."),
 ("Helm","Install Helm 3 for the packaging lab in Topic 5."),
 ("Lab repository","Clone the course labs from GitHub — the link is on your LMS course page."),
 ("Editor","Use VS Code with the YAML and Kubernetes extensions for editing manifests.")],
 kicker="LAB ENVIRONMENT",cols=2,size=14,accent=TEAL)

# ---------------- CORE CONCEPTS ----------------
section("CORE CONCEPTS","From Containers to Kubernetes","")
tile_grid("Why Did Kubernetes Happen?",[
 ("Physical servers","One application per box. Slow to provision, expensive, and mostly idle — utilisation often under 15%."),
 ("Virtual machines","Many VMs per host improved utilisation, but each carries a full guest operating system and boots in minutes."),
 ("Containers","Share the host kernel, start in milliseconds, and package the application with its dependencies."),
 ("Orchestration","Once you run hundreds of containers across many hosts, you need something to schedule and heal them — that is Kubernetes.")],
 kicker="THE PROGRESSION",cols=2,size=15)
compare_table("Virtual Machines vs Containers",
 ["Dimension","Virtual Machine","Container"],
 [["Isolation boundary","Hardware virtualisation (hypervisor)","Linux namespaces and cgroups"],
  ["Operating system","A full guest OS per VM","Shares the host kernel"],
  ["Typical size","Gigabytes","Tens to hundreds of megabytes"],
  ["Start-up time","Tens of seconds to minutes","Milliseconds to seconds"],
  ["Density per host","Tens","Hundreds"],
  ["Best for","Strong isolation, mixed OS kernels","Elastic, fast-moving microservices"]],
 kicker="TOPIC 2 · THE RUNTIME LAYER",accent=BLUE,
 note="Containers are lighter because they do not virtualise hardware — but they share the host kernel, so kernel-level isolation is weaker than a VM's.")
big_statement("Kubernetes is a control loop, not a deployment script.","You declare the state you want. Controllers watch the actual state and work continuously to close the gap — forever, not once.","THE CENTRAL IDEA",color=BLUE)
process_map("The Reconciliation Loop",[
 ("Declare","You submit the desired state as an object"),
 ("Store","The API server persists it in etcd"),
 ("Observe","A controller watches the actual state"),
 ("Diff","It compares actual against desired"),
 ("Act","It takes action to close the gap, then loops")],
 kicker="HOW EVERY CONTROLLER WORKS",color=BLUE,
 synthesis=("WHY IT MATTERS","Self-healing is not a feature bolted on — it is what falls out of running this loop forever. Delete a Pod and the loop simply notices the gap and refills it."))
tile_grid("Declarative vs Imperative",[
 ("Imperative","You issue commands describing HOW: kubectl run, kubectl scale. Fast for experiments, hard to review or repeat."),
 ("Declarative","You submit a manifest describing WHAT the end state should be: kubectl apply -f. Reviewable, version-controllable, repeatable."),
 ("Why declarative wins","The manifest in Git is the record of intent — anyone can read it, review it, and reproduce the whole environment from it."),
 ("The rule for this course","Experiment imperatively if it helps you learn; deliver declaratively. Every lab manifest is a YAML file you keep.")],
 kicker="TWO WAYS TO WORK",cols=2,size=15,accent=TEAL)
process_map("Kubernetes Architecture — Control Plane and Nodes",[
 ("kubectl","Sends your request to the API server"),
 ("kube-apiserver","Validates, authenticates and persists it"),
 ("etcd","Stores the entire cluster state"),
 ("kube-scheduler","Chooses a node for each new Pod"),
 ("kubelet","Starts the containers on that node")],
 kicker="TOPIC 1 · THE REQUEST PATH",color=BLUE,
 synthesis=("THE KEY INSIGHT","Every component talks only to the API server — never to each other and never directly to etcd. That single front door is what makes the architecture extensible."))
tile_grid("Control-Plane Components",[
 ("kube-apiserver","The front door. Every request — from kubectl, from controllers, from the kubelet — is authenticated, authorised, validated and served here."),
 ("etcd","A consistent, highly available key-value store holding all cluster state. The only stateful component; back it up or lose the cluster."),
 ("kube-scheduler","Watches for Pods with no node assigned, filters the nodes that could run them, scores the survivors, and binds the best one."),
 ("kube-controller-manager","Runs the built-in controllers — Deployment, ReplicaSet, Node, Job, endpoints — each running its own reconciliation loop."),
 ("cloud-controller-manager","Bridges to the cloud provider for load balancers, routes and node lifecycle when running on a managed platform."),
 ("Highly available in production","Three or five control-plane nodes with a quorum of etcd members — an even number gains you nothing.")],
 kicker="TOPIC 1 · WHAT DECIDES",cols=2,size=14)
tile_grid("Worker Node Components",[
 ("kubelet","The node agent. It registers the node, watches the API server for Pods bound to it, and drives the runtime to start containers."),
 ("Container runtime","containerd or CRI-O, reached through the Container Runtime Interface — it pulls images and runs the containers."),
 ("kube-proxy","Programmes iptables or IPVS rules so that the virtual IP of a Service reaches a healthy backing Pod."),
 ("Pods","Your workloads. One or more containers that share a network namespace, an IP address and any mounted volumes.")],
 kicker="TOPIC 1 · WHAT RUNS",cols=2,size=15,accent=TEAL)
worked_example("Reading a Kubernetes Manifest",
 "Every object you write this course has these same four top-level fields — learn to read them once.",
 ["apiVersion: apps/v1","kind: Deployment","metadata:","  name: storefront",
  "  namespace: kcna-lab","spec:","  replicas: 3","  selector:","    matchLabels:",
  "      app: storefront","  template:","    metadata:","      labels:",
  "        app: storefront","    spec:","      containers:","      - name: storefront",
  "        image: nginx:1.27"],
 [("apiVersion","Which API group and version validates this object — apps/v1 for Deployments, v1 for core objects."),
  ("kind","The type of object. The kind plus apiVersion tells the API server which schema to apply."),
  ("metadata","Name, namespace and labels — the identity by which everything else finds this object."),
  ("spec","The desired state you are declaring. The controllers write the matching status field back for you.")],
 kicker="TOPIC 1 · WORKED EXAMPLE",accent=TEAL)
tile_grid("The Workload Resources",[
 ("Pod","The smallest deployable unit. Rarely created directly — you almost always let a controller create it for you."),
 ("ReplicaSet","Keeps exactly N identical Pods running. Managed for you by a Deployment; you rarely write one by hand."),
 ("Deployment","The workhorse for stateless apps. Manages ReplicaSets to give you rolling updates, rollback and scaling."),
 ("StatefulSet","For workloads needing stable network identity and their own persistent storage — databases, queues, clustered stores."),
 ("DaemonSet","Runs exactly one Pod per node. The pattern for log collectors, monitoring agents and CNI plugins."),
 ("Job and CronJob","Run work to completion, once or on a schedule — batch processing, backups, report generation.")],
 kicker="TOPIC 1 · CHOOSING THE RIGHT CONTROLLER",cols=2,size=14)
decision_map("Which Workload Resource Should You Use?",
 "Does each replica need\nits own stable identity\nand storage?",
 ("YES — StatefulSet","Ordinal names (db-0, db-1), a PVC per replica, ordered rollout and a stable DNS name. Databases and clustered stores."),
 ("NO — Deployment","Interchangeable replicas, any Pod can serve any request, rolling updates in any order. Almost every stateless service."),
 kicker="TOPIC 1 · DESIGN DECISION",
 note="If the workload must run on every node instead, the answer is neither — use a DaemonSet. If it must finish and stop, use a Job.")
tile_grid("Labels, Selectors and Namespaces",[
 ("Labels","Key-value pairs on an object: app=storefront, tier=api, env=prod. They carry meaning your tooling can act on."),
 ("Selectors","How every controller and Service finds its objects. A Service has no list of Pods — it has a selector, matched continuously."),
 ("Why this matters","Loose coupling: scale a Deployment and the Service picks up the new Pods automatically, because the selector still matches."),
 ("Namespaces","A logical partition of the cluster for names, quotas and RBAC — dev, staging, prod, or one per team."),
 ("Not a security boundary alone","Namespaces separate names, not networks. Add NetworkPolicy and RBAC to make the boundary real."),
 ("Annotations","Non-identifying metadata for tools — build numbers, checksums, ingress configuration. Never used by selectors.")],
 kicker="TOPIC 1 · HOW OBJECTS FIND EACH OTHER",cols=2,size=14,accent=VIOLET)
process_map("How the Scheduler Places a Pod",[
 ("Watch","Find Pods with spec.nodeName empty"),
 ("Filter","Discard nodes that cannot run it"),
 ("Score","Rank the remaining feasible nodes"),
 ("Bind","Write the chosen node onto the Pod"),
 ("Start","The kubelet on that node takes over")],
 kicker="TOPIC 1 · FILTER THEN SCORE",color=VIOLET,
 synthesis=("WHY PODS GO PENDING","A Pod stays Pending when filtering leaves no feasible node — insufficient CPU or memory, an unmatched nodeSelector, or an untolerated taint. Always read the FailedScheduling event before guessing."))
compare_table("Requests vs Limits — What Each One Does",
 ["","Request","Limit"],
 [["Used by","The scheduler","The kubelet and the runtime"],
  ["Meaning","Guaranteed minimum for placement","Hard ceiling at runtime"],
  ["If CPU is exceeded","Not applicable","The container is throttled"],
  ["If memory is exceeded","Not applicable","The container is OOM-killed"],
  ["Omitting it","The Pod may be scheduled anywhere and starve","The container can consume the whole node"]],
 kicker="TOPIC 1 · RESOURCE MANAGEMENT",accent=AMBER,
 note="Requests determine where a Pod lands; limits determine what happens once it runs. Setting requests without limits is a common and expensive mistake.")
chart_slide("Where Course Time Goes — Topic Weighting",
 ["T1 Fundamentals","T2 Orchestration","T3 Cloud Native","T4 Observability","T5 Delivery"],
 [("Share of the KCNA exam (%)",[int(str(t["weighting"]).replace("%","") or 0) for t in C.TOPICS])],
 kicker="ALIGNED TO THE KCNA EXAM",accent=BLUE,kind="column",
 insight="Topic 1 alone is 46% of the KCNA exam — nearly half. If revision time is short, spend it on architecture, workload resources and scheduling.",
 number_format='0"%"')
tile_grid("The Cloud Native Landscape",[
 ("CNCF","The Cloud Native Computing Foundation hosts Kubernetes and hundreds of related projects under neutral governance."),
 ("Maturity levels","Sandbox (early), Incubating (proven adopters), Graduated (production-ready) — a real signal for your blueprint."),
 ("Graduated examples","Kubernetes, Prometheus, Envoy, containerd, Helm, Argo, Fluentd, etcd, Linkerd, OpenTelemetry."),
 ("Open standards","OCI (images), CRI (runtimes), CNI (networking), CSI (storage), OpenTelemetry (telemetry) — portability by design.")],
 kicker="TOPIC 3 PREVIEW",cols=2,size=15,accent=TEAL)
flow_h("The Journey Through This Course",[
 "Understand the architecture",
 "Orchestrate and secure containers",
 "Design for scale and resilience",
 "Observe what is actually happening",
 "Deliver changes safely and review"],kicker="TOPICS 1 TO 5",color=TEAL)

cards3("Anatomy of a Dockerfile",[
 (BLUE,"Base & setup",["FROM — pick a small, pinned base","WORKDIR — set the working directory","COPY / ADD — bring your files in","Each instruction becomes one layer"]),
 (TEAL,"Build steps",["RUN — install dependencies","Each line is one cached layer","Order steps so the cache is reused","Slow-changing steps go first"]),
 (VIOLET,"Runtime",["EXPOSE — document the port","ENV — runtime configuration","CMD / ENTRYPOINT — what runs","USER — drop root before running"])],
 kicker="TOPIC 2 · ONE INSTRUCTION = ONE LAYER")
compare_table("Single-Stage vs Multi-Stage Build",
 ["","Single stage","Multi-stage"],
 [["What ships","Compiler, source and dependencies","Only the built artifact"],
  ["Typical image size","~800 MB","~8 MB"],
  ["Attack surface","Shell, package manager, build tools","No shell, no package manager"],
  ["Build speed","One pass","Two stages, cached separately"],
  ["Use it when","Quick experiments","Anything you ship to production"]],
 kicker="TOPIC 2 · SHRINK THE IMAGE",accent=TEAL,
 note="COPY --from=builder pulls just the binary out of the build stage — the compiler and source never reach the final image.")
cards3("Multi-Container Pod Patterns",[
 (BLUE,"Sidecar",["Runs beside the main application","Shares an emptyDir volume","Log shipping, proxying, syncing","The most common pattern"]),
 (TEAL,"Init container",["Runs first, to completion","Pod shows Init:N/M while it runs","Seed a volume, wait for a dependency","Must succeed before the app starts"]),
 (VIOLET,"Adapter & Ambassador",["Adapter reshapes output for a consumer","Ambassador proxies outbound traffic","Both keep the app code unchanged","Standardise without rewriting"])],
 kicker="TOPIC 1 · ONE POD, MANY ROLES")
tile_grid("Run-to-Completion Workloads",[
 ("completions","How many successful Pod runs the Job needs before it is complete."),
 ("parallelism","How many Pods the Job may run at the same time."),
 ("backoffLimit","How many failures are tolerated before the Job is marked failed."),
 ("activeDeadlineSeconds","A hard wall-clock ceiling that overrides the backoff limit."),
 ("CronJob schedule","Standard cron syntax plus an optional timeZone field."),
 ("concurrencyPolicy","Allow, Forbid or Replace — what happens when a run overlaps the previous one.")],
 kicker="TOPIC 1 · JOBS AND CRONJOBS",cols=2,size=14)
cards3("Pick the Right Controller",[
 (BLUE,"Deployment",["Stateless, interchangeable Pods","Any number of replicas","Rolling updates and rollback","Almost every web service"]),
 (TEAL,"DaemonSet",["Exactly one Pod per node","Node-level agents","Scales with the cluster","Log collectors, CNI, exporters"]),
 (VIOLET,"StatefulSet",["Stable identity and storage","Ordered start and stop","db-0, db-1, db-2 by ordinal","Databases and queues"])],
 kicker="TOPIC 1 · THREE WORKLOAD SHAPES")
worked_example("Service Port Mapping — port, targetPort, nodePort",
 "Three port fields confuse almost everyone the first time. Read them once, carefully.",
 ["apiVersion: v1","kind: Service","metadata:","  name: web-svc","spec:",
  "  type: NodePort","  selector:","    app: web","  ports:",
  "  - port: 80","    targetPort: 8080","    nodePort: 30080"],
 [("port","The port clients use to reach the Service on its ClusterIP."),
  ("targetPort","The port the container itself is actually listening on."),
  ("nodePort","The port opened on every node, from the 30000–32767 range."),
  ("selector","How the Service finds its Pods — a label mismatch is the most common bug.")],
 kicker="TOPIC 2 · WORKED EXAMPLE",accent=BLUE)
tile_grid("Service DNS — Names, Not IPs",[
 ("The full name","<service>.<namespace>.svc.cluster.local — the FQDN always resolves from anywhere."),
 ("Same namespace","Just use the Service name: curl http://web-svc/api — the Pod's search list completes it."),
 ("Different namespace","Include the namespace: curl http://web-svc.production/api."),
 ("Who provides it","CoreDNS runs in kube-system and every Pod is configured to resolve through it."),
 ("Headless Services","clusterIP: None returns every Pod IP instead of one virtual IP — used by StatefulSets."),
 ("Empty Endpoints","If a Service has no endpoints, the selector does not match any Pod labels. Check that first.")],
 kicker="TOPIC 2 · CLUSTER DNS",cols=2,size=14,accent=TEAL)
process_map("Ingress — L7 Routing Architecture",[
 ("Internet","Client requests arrive on :443"),
 ("Ingress controller","Terminates TLS, reads the rules"),
 ("Ingress rules","host + path decide the target"),
 ("Service","The matching ClusterIP Service"),
 ("Pods","A healthy backing Pod serves it")],
 kicker="TOPIC 2 · ONE ENTRY POINT, MANY RULES",color=BLUE,
 synthesis=("SERVICES vs INGRESS","A Service exposes one workload at L4. An Ingress is a single HTTP entry point that routes by host and path to many Services — and terminates TLS on the way in."))
tile_grid("NetworkPolicy Patterns",[
 ("Default is wide open","With no policy, every Pod can reach every other Pod on any port. Isolation is opt-in."),
 ("Default-deny ingress","podSelector: {} with policyTypes: [Ingress] and no rules blocks all inbound traffic."),
 ("Default-deny egress","The same shape with policyTypes: [Egress] blocks all outbound traffic."),
 ("Always allow DNS","Egress policies must permit UDP port 53, or Pods can no longer resolve Service names."),
 ("Selecting sources","Allow by podSelector (Pods by label), namespaceSelector (a whole namespace) or ipBlock (a CIDR)."),
 ("Policies are additive","Multiple policies combine with a logical OR of their allow rules — nothing subtracts.")],
 kicker="TOPIC 2 · NETWORK ISOLATION",cols=2,size=14,accent=AMBER)
process_map("RBAC — How a Request Is Authorised",[
 ("Subject","A User, Group or ServiceAccount"),
 ("Binding","RoleBinding / ClusterRoleBinding"),
 ("Role","Role or ClusterRole is referenced"),
 ("Rules","verbs + resources are evaluated"),
 ("Decision","The API server allows or denies")],
 kicker="TOPIC 2 · AUTHORISATION",color=VIOLET,
 synthesis=("SCOPE IS THE TRAP","Role + RoleBinding is namespace-scoped; ClusterRole + ClusterRoleBinding is cluster-wide. A ClusterRole bound with a RoleBinding grants its rules in that one namespace only."))
tile_grid("ConfigMaps and Secrets — Decouple Config from Image",[
 ("ConfigMap","Non-secret key/value data. Create with --from-literal, --from-file or --from-env-file."),
 ("Secret","The same shape, but base64-encoded and more tightly controlled. Types: generic, tls, docker-registry."),
 ("Injecting one key","configMapKeyRef or secretKeyRef pulls a single key into an environment variable."),
 ("Injecting all keys","envFrom with configMapRef or secretRef brings the whole object in at once."),
 ("Mounting as files","A volume mount writes each key as a file — and volume-mounted ConfigMaps update live."),
 ("Base64 is not encryption","Anyone who can read the Secret can decode it. Restrict with RBAC and enable encryption at rest.")],
 kicker="TOPIC 2 · EXTERNAL CONFIGURATION",cols=2,size=14)
tile_grid("Run Containers Safely — securityContext",[
 ("What it sets","The user, group and privileges a container runs with."),
 ("Two levels","Pod-level applies to every container; container-level overrides it for one."),
 ("runAsNonRoot: true","Blocks any image whose default user is root — the single highest-value setting."),
 ("readOnlyRootFilesystem","Makes the container filesystem immutable; writeable paths must be explicit volumes."),
 ("Drop capabilities","capabilities.drop: [ALL] removes every Linux capability, then add back only what is needed."),
 ("allowPrivilegeEscalation: false","Stops a process gaining more privileges than its parent had.")],
 kicker="TOPIC 2 · LEAST PRIVILEGE",cols=2,size=14,accent=VIOLET)
cards3("Autoscaling — Three Axes",[
 (BLUE,"HPA — Horizontal",["Adds or removes Pod replicas","Driven by CPU, memory or custom metrics","Needs metrics-server and resource requests","The one you will use most"]),
 (TEAL,"VPA — Vertical",["Right-sizes requests and limits","Learns from historic usage","Installed as an add-on","Do not run it on the same target as an HPA"]),
 (VIOLET,"Cluster Autoscaler",["Adds or removes whole nodes","Reacts to unschedulable Pods","Provided by the cloud platform","The HPA is useless without capacity"])],
 kicker="TOPIC 3 · SCALE PODS, RESOURCES OR NODES")
cards3("Three Probes, Three Jobs",[
 (BLUE,"livenessProbe",["'Is it still working?'","Restarts a hung or deadlocked container","Too aggressive = restart loops","Handler: httpGet, tcpSocket or exec"]),
 (TEAL,"readinessProbe",["'Can it serve traffic yet?'","Removes the Pod from Service endpoints","Never restarts the container","The one that prevents 502s on rollout"]),
 (VIOLET,"startupProbe",["'Has it finished booting?'","For slow-starting legacy apps","Blocks the other two until it passes","Prevents premature liveness restarts"])],
 kicker="TOPIC 3 · CONTAINER HEALTH")
tile_grid("Govern Resource Consumption",[
 ("ResourceQuota","Caps what a whole namespace may consume — Pod count, total requests and total limits."),
 ("LimitRange","Enforces per-container defaults, default requests and maximum values."),
 ("They work together","In a quota-enforced namespace, a Pod with no resource block is rejected unless a LimitRange supplies defaults."),
 ("Units","CPU is measured in millicores (600m = 0.6 of a core); memory in bytes (100Mi, 2Gi)."),
 ("Troubleshooting","kubectl describe quota shows Used against Hard — the first place to look."),
 ("Why it matters","Quotas are how a shared cluster stays fair, and how one team's bug stops being everyone's outage.")],
 kicker="TOPIC 3 · GUARDRAILS",cols=2,size=14,accent=AMBER)
cards3("Deployment Strategies",[
 (BLUE,"Rolling update",["The default strategy","maxSurge / maxUnavailable tune it","Zero downtime with readiness probes","Old and new run side by side briefly"]),
 (TEAL,"Recreate & Blue/Green",["Recreate: stop all, then start new","Causes downtime — but no version overlap","Blue/green: deploy idle, then switch","Switch is a Service selector change"]),
 (VIOLET,"Canary",["Small percentage to the new version","Watch the metrics before committing","Promote or roll back on evidence","Lowest blast radius of the four"])],
 kicker="TOPIC 5 · CHOOSING A RELEASE PROCEDURE")

# ---------------- TOPICS + ACTIVITIES ----------------
TOPIC_ACTS = {t["num"]: [a for a in ACTIVITIES if a["topic"]==t["num"]] for t in C.TOPICS}
CARD_COLORS=[BLUE,TEAL,VIOLET]
for t in C.TOPICS:
    section(f"TOPIC {t['code']}", t["title"], t["code"], t["subtitle"])
    cons=t["concepts"]
    half=(len(cons)+1)//2
    for ci,chunk in enumerate([cons[:half],cons[half:]]):
        if not chunk: continue
        suffix="" if ci==0 else " (continued)"
        tile_grid(f"Key Concepts — {t['title']}{suffix}", chunk,
                  kicker=f"KCNA EXAM WEIGHTING {t['weighting']}", cols=2, size=14)
    acts=TOPIC_ACTS[t["num"]]
    third=(len(acts)+2)//3
    groups=[acts[i:i+third] for i in range(0,len(acts),third)][:3]
    while len(groups)<3: groups.append([])
    cards=[]
    for gi,g in enumerate(groups):
        _lbl=("—" if not g else (f"Lab {g[0]['num']}" if g[0]['num']==g[-1]['num']
                                 else f"Labs {g[0]['num']}–{g[-1]['num']}"))
        cards.append((CARD_COLORS[gi], _lbl,
                      [a["title"] for a in g] if g else ["—"]))
    cards3(f"Hands-On Labs — {t['title']}", cards, kicker="WHAT YOU'LL DO")
    for a in acts:
        activity_overview(f"LAB {a['num']}", a["title"], a["desc"], a["build"], a["services"],
                          kicker=f"TOPIC {t['code']} · HANDS-ON",
                          objective=a.get("objective"), test=a.get("test"))
        if a.get("files"):
            tile_grid(f"Lab {a['num']} — Files in Your Lab Folder",
                      [(f, d) for (f, d) in a["files"]],
                      kicker=f"labs/lab-{a['num']:02d}-… · MANIFESTS & MOCK DATA",
                      cols=1 if len(a["files"])<=4 else 2, size=14, accent=AMBER)
        stg=[]
        for (stext,scmd) in a["steps"][:5]:
            lbl=stext.split(",")[0].split(" and ")[0].split(" (")[0].strip()
            cap=scmd.split("\n")[0].strip() if scmd else ""
            stg.append((_ellipsis(lbl,44), _short_cmd(cap,30) if cap else ""))
        if len(stg)>=3:
            process_map(f"How Lab {a['num']} Runs", stg,
                        kicker=f"LAB {a['num']} · PROCESS MAP", color=TEAL,
                        synthesis=("THE POINT", a["objective"]))
        allsteps=a["steps"]
        chunks=[allsteps[i:i+4] for i in range(0,len(allsteps),4)]
        for ci,ch in enumerate(chunks):
            steps_slide(a["title"], ch, kicker=f"LAB {a['num']} · PROCEDURE",
                        part=(f"Part {ci+1}/{len(chunks)}" if len(chunks)>1 else None),
                        start=ci*4+1)
        test_slide(a["title"], a["test"], kicker=f"LAB {a['num']} · VERIFY",
                   troubleshoot=a.get("troubleshoot"))
    content(f"Recap — {t['title']}",
            ["You can now: "+a["objective"] for a in {x["objective"]:x for x in acts}.values()][:6],
            kicker="TOPIC RECAP", size=17)

# ---------------- CLOSE ----------------
section("WRAP-UP","Course Summary & Next Steps","")
tile_grid("What You Achieved",[
 ("LO1 · Kubernetes proof of concept","Bootstrapped a cluster, mapped every control-plane and node component, drove the API directly, and built Pods, Deployments and scheduling constraints."),
 ("LO2 · Solution architecture","Built OCI images, exposed workloads with Services and Ingress, secured them with RBAC, Secrets and NetworkPolicy, and persisted data with PVCs and StatefulSets."),
 ("LO3 · Technical blueprint","Autoscaled with the HPA, designed a resilient multi-tier architecture with probes and disruption budgets, and justified components against open standards."),
 ("LO4 · Observability","Deployed Prometheus, instrumented an application, queried the golden signals with PromQL, alerted on symptoms and costed a right-sizing recommendation."),
 ("LO5 · System reviews","Performed zero-downtime rollouts and canaries, packaged with Helm and Kustomize, and closed the loop with GitOps reconciliation and a structured system review.")],
 kicker="LEARNING OUTCOMES",cols=1,size=13)
tile_grid("Continue Your Learning",[
 ("Official documentation","https://kubernetes.io/docs/ — the reference for every object and field you met this course."),
 ("Sit the KCNA exam","This course is aligned to the five CNCF KCNA domains and their weightings — book while it is fresh."),
 ("Rebuild the labs","Redo each lab from an empty folder until writing the manifests is automatic."),
 ("Run a real cluster","Move from minikube to a managed cluster — EKS, AKS or GKE — and repeat Topics 3 to 5."),
 ("Adopt GitOps","Put your manifests in Git and install Argo CD or Flux to reconcile them for real."),
 ("Join the community","CNCF Slack, KubeCon talks and the Kubernetes SIGs are all open to you.")],
 kicker="NEXT STEPS",cols=2,size=14)
tile_grid("Recommended Courses",[(rc,"") for rc in C.RECOMMENDED_COURSES],
 kicker="CONTINUE WITH TERTIARY INFOTECH",cols=1,size=15)
tile_grid("Support",[
 ("Email","enquiry@tertiaryinfotech.com"),
 ("Telephone","+65 6100 0613"),
 ("Website","www.tertiarycourses.com.sg"),
 ("LMS / TMS","https://lms-tms.tertiaryinfotech.com"),
 ("Course page",C.COURSE_URL),
 ("Practice exam","https://exams.tertiaryinfotech.com")],
 kicker="WE'RE HERE TO HELP",cols=2,size=14)
tile_grid("Assessment",[
 ("Written Assessment (SAQ)","1 hour · open book · short-answer knowledge questions across Topics 1–5."),
 ("Practical Performance (PP)","1 hour · open book · hands-on Kubernetes tasks drawn from the labs."),
 ("Digital attendance","Remember to take the Assessment digital attendance (TRAQOM) before you start."),
 ("Submit on the LMS","Upload your completed answers at https://lms-tms.tertiaryinfotech.com/")],
 kicker="WRAP-UP",cols=2,size=15)
process_map("Assessment Flow",[
 ("TRAQOM survey","Scan the QR code on the LMS"),
 ("Digital attendance","Scan the SSG assessment QR"),
 ("Sit WA then PP","Open book · 1 hour each"),
 ("Submit on the LMS","Upload your completed answers"),
 ("Sign the record","Sign the Assessment Summary Record")],
 kicker="ON ASSESSMENT DAY",color=BLUE,
 synthesis=("REMEMBER","All five steps are mandatory for WSQ funding — missing the digital attendance or the TRAQOM survey can invalidate your claim."))
tile_grid("Digital Attendance (Mandatory)",[
 ("Three times a day","Take the AM, PM and Assessment digital attendance — mandatory for every WSQ-funded course."),
 ("Trainer shows the QR","The trainer or administrator displays the digital attendance QR code from the SSG portal."),
 ("Scan and submit","Scan the QR code with your mobile phone camera and submit your attendance."),
 ("75% minimum","A minimum of 75% attendance is required to be eligible for assessment and funding.")],
 kicker="TRAQOM · SSG DIGITAL ATTENDANCE",cols=2,size=15)
big_statement("Thank You!","You can now design, deploy, observe and operate containerised applications on Kubernetes using cloud native architecture.","HAPPY ORCHESTRATING",color=TEAL)

# ---------------- restrained motion pass ----------------
DIVIDER_IDS=set()
for s in prs.slides:
    txts=[sh.text_frame.text for sh in s.shapes if sh.has_text_frame]
    joined=" ".join(txts)
    is_div=any(k in joined for k in ("COURSE ADMINISTRATION","CORE CONCEPTS","WRAP-UP")) or \
           any(t["title"] in joined and f"TOPIC {t['code']}" in joined for t in C.TOPICS)
    _transition(s,"push" if is_div else "fade",speed="fast" if not is_div else "med")

OUT=os.path.join(REPO,"courseware",f"{C.SHORT_TITLE}-{C.VERSION}.pptx")
prs.save(OUT)
print(f"Saved {OUT}  ({len(prs.slides.__iter__.__self__._sldIdLst)} slides)")
