"""Builds every public Asdale Dynamics product deck from ONE source, so they never disagree.

  assets/pdf/toskr-promotional-brief.pdf       4 A4 pages, for buyers
  assets/pdf/toskr-nvidia-inception-deck.pdf   15 slides, for NVIDIA Inception reviewers
  assets/pdf/asdale-dynamics-pitch-deck.pdf    15 slides, company overview

Run from the repo root:  uv run --with playwright python tools/decks/build_decks.py
Shared facts (price, status, missions, pillars) are at the top: change them once, rebuild all three.
Copy rules: be ambitious about what Toskr is being built to do, exact about what exists today.
"""
import json, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "assets/pdf"
uri = lambda p: (ROOT / p).as_uri()
EMAIL = "dylan.asdale@asdaledynamics.com"
DATE = "December 2026"

# ---------------------------------------------------------------- shared facts
PROMISE = "One sentence in.<br><em>Finished work</em> out."
ONE_LINER = ("Toskr turns the AIs and apps already on your computer into one team. "
             "You give it a goal. It plans the job, puts the right AI on each part, and brings back finished work.")
PRICE_1 = ("$39.99 once", "Yours for life.", "Our thank-you for backing Toskr early. No recurring Toskr fee.")
PRICE_2 = ("Subscription", "Price to be set.", "A recurring fee for customers who join after the early-adopter offer ends.")
BILLING = "Toskr never starts paid AI usage, overages, credit purchases or upgrades. When an allowance runs out, it stops and tells you."
STATUS = "In development. Not on sale yet. Capabilities and prices here are planned."

MISSIONS = [
    ("Launch it", "“Take my notes and get this product ready to launch.”",
     "Market research, website, pitch deck, pricing model, launch video and campaign, all telling the same story."),
    ("Ship it", "“Fix the ten most-reported bugs and prepare the release.”",
     "Reads the reports, puts coding agents on separate fixes, runs the tests and hands you a release to approve."),
    ("Move it", "“Move 2,000 records out of this old program and into the new one.”",
     "Works both apps by their screens, with no API or export needed, then checks every record against the original."),
    ("Teach it", "“Turn this 400-page manual into a full course.”",
     "Lessons, slides, narrated videos, quizzes and an answer key, each one checked against the source."),
    ("Win it", "“Find every grant and startup program I qualify for.”",
     "Hunts daily, checks the rules, drafts each application from your real facts and lines them up for your signature."),
    ("Close it", "“Get three years of business records ready for my accountant.”",
     "Matches receipts to statements, builds the workbook, flags what is missing and links every figure to its source."),
]
PILLARS = [
    ("One team", "Every AI you own, working together", "Claude, ChatGPT, Gemini, coding agents and everyday apps each take the part they are best at. Toskr runs the job."),
    ("One memory", "Never explain yourself twice", "One encrypted memory on your PC, shared by every AI you connect. Your projects, decisions and preferences are already known."),
    ("Night shift", "Hand it over at 9. Review at 7.", "Long jobs run while you sleep. A morning brief shows what is done, what changed and what needs you."),
    ("No waste", "Get everything you pay for", "Toskr tracks every plan, limit, reset and expiring credit, so the AI you already bought gets used."),
]
TRUST = [
    ("Control", "You set the dial", "From “ask me everything” to full autonomy, per app and per kind of action. Sending, posting, deleting and paying each have their own switch."),
    ("Kernel", "A guard the AI can't talk past", "Every action goes through a separate Rust trust kernel. The model can only propose; the kernel decides."),
    ("Undo", "Rewind", "File changes are journaled so you can roll them back. A Stop button halts the whole team."),
    ("Receipts", "Proof, not promises", "Every step leaves a receipt from what actually ran. Toskr never reports work it did not do."),
]
BUILT = [
    "Native Windows app with a Rust trust kernel, setup wizard and per-app permissions",
    "Scanner that finds the AI apps, tools and models on a PC, and local app control",
    "Encrypted shared memory with imports, backups and connections to AI clients",
    "Built-in runtime for a free AI model that runs on the PC",
]
SMALL = "Claude, ChatGPT, Gemini, NVIDIA and other names belong to their owners. No partnership or endorsement is implied."

# lane, job, start, end (hours after 9 PM), result
LANES = [
    ("Toskr", "Plan", 0, 1.0, "k"),
    ("Gemini", "Market research", 1.0, 3.4, ""),
    ("Claude", "Story and website", 2.0, 5.6, ""),
    ("ChatGPT", "Images, emails, ads", 3.0, 6.0, ""),
    ("Excel", "Pricing model", 3.0, 5.0, ""),
    ("PowerPoint", "Investor deck", 5.0, 7.3, ""),
    ("Video editor", "Launch film", 5.8, 8.4, ""),
    ("Toskr", "Check everything", 6.8, 9.2, "k"),
    ("You", "Approve", 9.2, 10.5, "y"),
]

def mission():
    span = 10.5
    rows = "".join(
        f'<div class="ln"><b>{who}</b><div class="tr"><i class="{c}" style="left:{a/span*100:.2f}%;width:{(b-a)/span*100:.2f}%"><span>{job}</span></i></div></div>'
        for who, job, a, b, c in LANES)
    hours = "".join(f'<u style="left:{h/span*100:.2f}%">{t}</u>' for h, t in ((0, "9 PM"), (3, "12 AM"), (6, "3 AM"), (9.2, "6 AM")))
    return (f'<div class="ms"><div class="mh"><span class="dot"></span>“Take my notes and get this product <em>ready to launch</em>.”</div>'
            f'<div class="ln hr"><b></b><div class="tr">{hours}</div></div>{rows}'
            '<div class="mr"><b>Waiting for you</b><span>Website</span><span>Investor deck</span><span>Pricing model</span><span>Launch film</span><span>Campaign</span></div></div>')

def cards(cols, rows, cls=""):
    return f'<div class="g c{cols} {cls}">' + "".join(
        f'<div class="card"><small>{t}</small><h3>{h}</h3><p>{b}</p></div>' for t, h, b in rows) + "</div>"

def bullets(rows): return "<ul>" + "".join(f"<li>{r}</li>" for r in rows) + "</ul>"
def head(k, t, lead=""): return f'<div class="k">{k}</div><h2>{t}</h2>' + (f'<p class="lead">{lead}</p>' if lead else "")
def facts(rows): return "<dl>" + "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in rows) + "</dl>"
def mark(color, size):
    svg = (ROOT / "assets/img/toskr-mark.svg").read_text(encoding="utf-8").replace("#ff3fa4", color)
    return svg.replace("<svg ", f'<svg width="{size}" height="{size}" ', 1)
def pricing():
    return "".join(f'<div class="plan {c}"><small>{s}</small><div class="pr">{a}</div><b>{b}</b><p>{t}</p></div>'
                   for c, s, (a, b, t) in (("hot", "Step 1 · Early adopters", PRICE_1), ("", "Step 2 · Everyone after", PRICE_2)))
def brief_mock():
    rows = [("Done", "Launch kit is ready. Every link and figure was checked."),
            ("Needs you", "Approve the website before it goes live."),
            ("Expiring", "One cloud credit ends Friday. Two projects could use it."),
            ("Reset", "Your weekly AI limits are fresh again."),
            ("Found", "Three new programs you qualify for. Drafts are ready.")]
    return '<div class="mb"><div class="mh">Good morning. <em>Here is what happened.</em></div>' + "".join(
        f'<div class="br"><b>{a}</b><span>{b}</span></div>' for a, b in rows) + "</div>"

# ---------------------------------------------------------------- styling
PINK = dict(bg="#07060a", a="#ff3fa4", a2="#ff8cc6", t="#f7eff4", t2="#cfbfc9", t3="#a08f9a", ln="rgba(255,140,198,.26)",
            g1="rgba(176,107,255,.22)", g2="rgba(255,46,136,.18)", soft="rgba(255,63,164,.12)", on="#22020f")
GREEN = dict(bg="#0b0f06", a="#a4e13c", a2="#c4ee7c", t="#f4f8ec", t2="#c6d0b8", t3="#94a083", ln="rgba(164,225,60,.26)",
             g1="rgba(118,185,0,.24)", g2="rgba(118,185,0,.16)", soft="rgba(118,185,0,.14)", on="#101a02")

def css(c, w, h, u):
    return f"""
@font-face{{font-family:Bluu;font-weight:700;src:url('{uri("assets/fonts/BluuNext-Bold.woff2")}')}}
@font-face{{font-family:Bluu;font-weight:700;font-style:italic;src:url('{uri("assets/fonts/BluuNext-Bolditalic.woff2")}')}}
@font-face{{font-family:Hanken;font-weight:100 900;src:url('{(HERE / "HankenGrotesk-latin.woff2").as_uri()}')}}
@page{{size:{w}px {h}px;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}}
html{{font-size:{u}px}}body{{width:{w}px;background:{c['bg']};color:{c['t']};font-family:Hanken,sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
section{{width:{w}px;height:{h}px;position:relative;overflow:hidden;break-after:page;display:flex;flex-direction:column;justify-content:center;
 background:radial-gradient(60% 70% at 100% 0,{c['g1']},transparent 70%),radial-gradient(55% 60% at 0 100%,{c['g2']},transparent 70%),{c['bg']}}}
section:last-child{{break-after:auto}}
.stars{{background:linear-gradient(90deg,rgba(7,6,10,.95) 35%,rgba(7,6,10,.3)),url('{uri("assets/img/galaxy-1600.jpg")}') center/cover}}
h1,h2,h3,.pr,.mh{{font-family:Bluu,serif;font-weight:700;line-height:1.08}}em{{color:{c['a']}}}
h1{{font-size:6.6rem}}h2{{font-size:3.9rem}}h3{{font-size:1.75rem;line-height:1.15;margin-bottom:.6rem}}
.k,small{{display:block;letter-spacing:.16em;text-transform:uppercase;font-weight:650;color:{c['a2']}}}
.k{{font-size:1.1rem;margin-bottom:1rem}}small{{font-size:.88rem;margin-bottom:.7rem}}
p,li,dd,dt{{font-size:1.35rem;line-height:1.45;color:{c['t2']}}}.lead{{font-size:1.8rem;line-height:1.42;max-width:94rem;margin-top:1.3rem}}
.lead strong,p strong,li strong{{color:{c['t']}}}
.g{{display:grid;gap:1.4rem;margin-top:2.4rem}}.c2{{grid-template-columns:1fr 1fr}}.c3{{grid-template-columns:repeat(3,1fr)}}.c4{{grid-template-columns:repeat(4,1fr)}}
.card,.plan,.box{{border:1px solid {c['ln']};border-radius:1.2rem;padding:1.7rem 1.8rem;background:rgba(255,255,255,.035)}}
.q h3{{font-style:italic}}
.split{{display:grid;grid-template-columns:1fr 1fr;gap:3.4rem;align-items:center}}
ul{{list-style:none}}li{{position:relative;padding-left:1.7rem;margin-bottom:.9rem}}li:before{{content:'';position:absolute;left:0;top:.6rem;width:.65rem;height:.65rem;background:{c['a']};transform:rotate(45deg)}}
dl{{display:grid;grid-template-columns:15rem 1fr;margin-top:2rem}}dt,dd{{padding:1rem 0;border-bottom:1px solid {c['ln']}}}dt{{color:{c['a2']}}}
.note{{margin-top:1.8rem;font-size:1.15rem;color:{c['t3']}}}
.plan .pr{{font-size:3.2rem;margin:.6rem 0 .7rem}}.plan b{{display:block;font-size:1.4rem;margin-bottom:.5rem}}
.hot{{border:2px solid {c['a']};background:{c['soft']}}}.hot .pr{{color:{c['a']}}}
.foot{{position:absolute;display:flex;justify-content:space-between;letter-spacing:.1em;text-transform:uppercase;color:{c['t3']};font-size:.88rem}}
.ms,.mb{{border:1px solid {c['ln']};border-radius:1.4rem;padding:1.8rem 2rem;background:rgba(0,0,0,.42)}}
.mh{{font-size:2rem;margin-bottom:1.2rem}}.dot{{display:inline-block;width:.9rem;height:.9rem;border-radius:50%;background:{c['a']};margin-right:1rem;box-shadow:0 0 1.2rem {c['a']}}}
.ln{{display:grid;grid-template-columns:8.6rem 1fr;align-items:center;height:2.75rem}}.ln>b{{font-size:1.15rem;font-weight:600}}
.tr{{position:relative;height:100%;border-left:1px solid {c['ln']}}}.hr{{height:1.7rem}}.hr .tr{{border:0}}
.tr u{{position:absolute;font-size:.92rem;text-decoration:none;color:{c['t3']}}}
.tr i{{position:absolute;top:.3rem;bottom:.3rem;border-radius:.6rem;font-style:normal;background:{c['soft']};border:1px solid {c['a']}}}
.tr i span{{position:absolute;left:.8rem;top:50%;transform:translateY(-50%);white-space:nowrap;font-size:1.05rem;color:{c['t']}}}
.tr i.k{{background:rgba(255,255,255,.1);border-color:rgba(255,255,255,.5);margin:0;letter-spacing:0;text-transform:none;font-weight:400}}
.tr i.y{{background:{c['a']}}}.tr i.y span{{color:{c['on']};font-weight:750}}
.tr i.left span{{left:auto;right:calc(100% + .7rem)}}
.mr{{display:flex;gap:.8rem;align-items:center;margin-top:1.3rem;padding-top:1.2rem;border-top:1px solid {c['ln']};flex-wrap:wrap}}.mr b{{font-size:1.1rem;margin-right:.4rem}}
.mr span{{font-size:1.05rem;border:1px solid {c['ln']};border-radius:99px;padding:.35rem 1rem;color:{c['a2']}}}
.br{{display:grid;grid-template-columns:8.5rem 1fr;padding:1.05rem 0;border-top:1px solid {c['ln']};font-size:1.3rem;line-height:1.4}}.br b{{color:{c['a2']}}}.br span{{color:{c['t2']}}}
"""

SLIDE = "section{padding:3.4rem 5.6rem 4.4rem}.foot{left:5.6rem;right:5.6rem;bottom:1.9rem}h2{font-size:3.6rem}.k{font-size:1rem}.g{gap:1.2rem;margin-top:2rem}.card{padding:1.5rem 1.6rem}.g.q{margin-top:1.2rem;gap:1rem}.g.q .card{padding:1.05rem 1.35rem}.g.q p{font-size:1.18rem;line-height:1.38}.g.q h3{font-size:1.42rem}.g.q small{margin-bottom:.45rem}.g.q+.note{margin-top:1rem}.split .ms .mh{font-size:1.75rem}"
PAGE = """section{padding:3.4rem 3.4rem 4rem;justify-content:flex-start}.foot{left:3.4rem;right:3.4rem;bottom:1.7rem}
h1{font-size:4.1rem}h2{font-size:2.9rem}.lead{font-size:1.45rem}.g{margin-top:1.5rem;gap:1.1rem}.card{padding:1.3rem 1.4rem}
p,li{font-size:1.2rem}h3{font-size:1.45rem}.k{font-size:.95rem}small{font-size:.82rem}.sec{margin-top:2.2rem}.ms{margin-top:2rem;padding:1.5rem}.mh{font-size:1.6rem}
.ln{grid-template-columns:7.2rem 1fr}.brand{display:flex;gap:1.3rem;align-items:center;margin-bottom:2.2rem}.brand b{font:700 2.5rem Bluu}.brand small{margin:.2rem 0 0}
.bar{border:1px solid;border-radius:1.2rem;padding:1.4rem 1.6rem;margin-top:1.8rem;display:flex;justify-content:space-between;align-items:center;gap:2rem}.bar b{font:700 1.8rem/1.2 Bluu}.bar a{color:inherit}
.faq h3{font:700 1.25rem Hanken;margin-bottom:.35rem}.faq{gap:1.5rem 2rem}.note{font-size:.98rem;margin-top:1.1rem}.br{padding:.75rem 0;font-size:1.15rem}.mb{padding:1.3rem 1.6rem}.g.q p{font-size:1.15rem}.g.q h3{font-size:1.35rem}"""

def doc(title, style, pages, left):
    n = len(pages)
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title><style>{style}</style>' + "".join(
        f'<section class="{c}">{b}<div class="foot"><span>{left}</span><span>{i:02d} / {n:02d}</span></div></section>'
        for i, (c, b) in enumerate(pages, 1)) + "</html>"

MISSION_ROWS = [(a, b, c) for a, b, c in MISSIONS]
PLAN_NOTE = '<p class="note">Illustration of a mission Toskr is being built to run.</p>'
ROADMAP = [
    ("Working privately", "The foundation", "Trust kernel, app scanner, permissions, app control, shared encrypted memory and a local model runtime."),
    ("Next", "The chief of staff", "Every credit, limit and reset tracked. Daily opportunity hunting. The morning brief."),
    ("Then", "The team", "One chat for every AI, with Toskr choosing who does what and running whole missions."),
    ("Launch and beyond", "The night shift", "Unattended missions, signed Windows and Linux releases, always-on server mode, macOS and voice."),
]

# ---------------------------------------------------------------- 1. buyer brief
def brief():
    faq = [
        ("Can I buy it today?", "Not yet. Toskr is in development and not on sale. Features and prices are planned and may change."),
        ("Which AIs will it work with?", "Claude, ChatGPT and Gemini through their official tools and your own sign-in. Other apps are operated on your PC."),
        ("Do I need to pay for AI?", "No. Toskr has its own free model that runs on your PC. The more AI plans you have, the bigger the team."),
        ("Will it use my plan limits?", "Yes, work done through your plans counts toward them, as if you did it yourself. Toskr tracks what is left."),
        ("What will it run on?", "Windows 11 and Linux first, then macOS. An NVIDIA RTX card makes the local model faster but is not required."),
        ("Where does my data live?", "Memory and keys stay on your PC. Work you send to a cloud AI goes to that provider."),
    ]
    p = [
        ("", f'''<div class="brand">{mark(PINK["a"], 62)}<div><b>Toskr</b><small>Every AI you own. One team.</small></div></div>
<h1>{PROMISE}</h1><p class="lead">{ONE_LINER}</p>{mission()}{PLAN_NOTE}
<div class="bar hot"><div><b>{PRICE_1[0]} for early adopters. Yours for life.</b><p>Then a subscription for new customers. Planned pricing.</p></div><small style="margin:0;white-space:nowrap">In development</small></div>'''),
        ("", head("What you hand over", "Don't give it a chore.<br>Give it <em>the whole job.</em>", "These are the missions Toskr is being built to finish. You state the outcome. It works out the rest.")
         + cards(2, MISSION_ROWS, "q") + f'<div class="sec">{brief_mock()}</div><p class="note">Example of the planned morning brief.</p>'),
        ("", head("Why it is different", "Other AIs want to be your only one.<br>Toskr puts <em>all of them</em> to work.") + cards(2, PILLARS)
         + '<div class="k sec">Power you can actually trust</div>' + cards(2, TRUST)
         + f'<div class="card" style="margin-top:1.8rem"><h3>No surprise AI bill. Ever.</h3><p>{BILLING}</p></div>'),
        ("", head("Planned pricing", "Get in early. <em>Pay once.</em>") + f'<div class="g c2">{pricing()}</div>'
         + '<div class="k sec">Where it stands today</div><p>Toskr is a real app in private development, not yet released. Already running in the private Windows build:</p><div style="margin-top:1rem">' + bullets(BUILT) + "</div>"
         + '<div class="k sec">Good questions</div><div class="g c2 faq" style="margin-top:.4rem">' + "".join(f"<div><h3>{q}</h3><p>{a}</p></div>" for q, a in faq) + "</div>"
         + f'<div class="bar hot"><div><b>Be one of the first.</b><p>Write to <strong><a href="mailto:{EMAIL}">{EMAIL}</a></strong></p></div><p>asdaledynamics.com</p></div><p class="note">© 2026 Asdale Dynamics, LLC. {SMALL}</p>'),
    ]
    return doc("Toskr Promotional Brief | Asdale Dynamics", css(PINK, 1000, 1414, 15.4) + PAGE, p, f"Asdale Dynamics · Toskr · {DATE}"), 1000, 1414

# ---------------------------------------------------------------- 2. NVIDIA Inception deck
def inception():
    arch = [
        ("Goal", "Mission planner", "Breaks one sentence into a graph of jobs, each with a definition of done."),
        ("Team", "Router", "Matches each job to a local model, a connected AI or an ordinary program."),
        ("Memory", "Shared brain", "Encrypted, on the PC, and searchable by every connected AI over MCP."),
        ("Hands", "App control", "Windows UI Automation and Linux AT-SPI operate real apps, with or without an API."),
        ("Guard", "Trust kernel", "Rust. Checks every action against the user's rules before it can run."),
        ("Proof", "Verifier", "Tests, file hashes and screen state confirm the result before it is reported."),
    ]
    p = [
        ("", f'''<div class="k">Asdale Dynamics, LLC · Avon, Indiana</div><div style="display:flex;align-items:center;gap:2.6rem;margin:1.5rem 0 2rem">{mark(GREEN["a"], 150)}<h1 style="font-size:8.6rem">Toskr<em>.</em></h1></div>
<h2>Every AI you own. <em>One team.</em></h2><p class="lead">{ONE_LINER}</p><p class="note">NVIDIA Inception application · {DATE} · Dylan Asdale, Founder &amp; CEO</p>'''),
        ("", head("The problem", "We were promised an AI workforce.<br>We got <em>a pile of tabs.</em>") + cards(4, [
            ("01", "You are the project manager", "People copy work between Claude, ChatGPT, Gemini and their own apps, all day, by hand."),
            ("02", "Every AI starts from zero", "Each one forgets what the others know, so the same story gets told over and over."),
            ("03", "Paid power sits idle", "Limits reset unused and credits expire, while new agents ask for another key and another bill."),
            ("04", "Nobody works the night shift", "Close the chat window and most of the work stops with it.")])),
        ("", head("The vision", PROMISE.replace("<br>", " "), "Toskr is the layer above every model: one place that knows your goal, your tools and your history, and runs the whole job on your own computer.") + cards(4, PILLARS)),
        ("", f'<div class="split" style="grid-template-columns:.62fr 1.38fr;gap:3rem"><div>{head("Signature mission", "A product launch, <em>overnight.</em>")}<p class="lead" style="font-size:1.55rem">Six tools. One shared set of facts. Every link, figure and claim checked before a person sees it.</p><p class="lead" style="font-size:1.55rem">Nothing goes public until you approve it.</p>{PLAN_NOTE}</div>{mission()}</div>'),
        ("", head("What people will hand over", "Not chores. <em>Whole jobs.</em>") + cards(3, MISSION_ROWS, "q") + '<p class="note">Target missions. These define what “finished” means for the product.</p>'),
        ("", head("How it works", "A team needs more than <em>a chatbot.</em>", "Six parts turn a goal into checked, finished work.") + cards(3, arch)),
        ("", f'<div class="split"><div>{head("One memory", "Tell one AI.<br><em>They all know.</em>")}<p class="lead">Projects, decisions and preferences live in one encrypted store on the PC. Connected AI apps can search it and add to it.</p><p class="lead">Switch models tomorrow and lose nothing. The memory belongs to the person, not the provider.</p></div><div class="box"><small>Running in the private build</small>'
             + bullets(["Encrypted, compressed local store", "Imports from AI chat exports, notes, documents, Google Drive and Gmail", "Memory tools for Claude, Codex, Gemini CLI and Cursor over MCP", "Encrypted backups to a folder or a private repository", "Separate permission to remember and to share"]) + '<p class="note">Live account integrations are still being validated.</p></div></div>'),
        ("", f'<div class="split"><div>{head("The night shift", "Hand it over at 9.<br><em>Review at 7.</em>")}<p class="lead">Long missions keep moving while you sleep, inside the limits you set. The morning brief is the handoff: what is done, what changed, what is about to expire and what needs a decision.</p><p class="note">Example of the planned morning brief.</p></div>{brief_mock()}</div>'),
        ("", head("Trust", "Autonomy is only useful<br>if you can <em>sleep through it.</em>") + cards(4, TRUST) + f'<p class="lead" style="font-size:1.5rem"><strong>No surprise AI bill.</strong> {BILLING}</p>'),
        ("", head("Why NVIDIA", "The RTX PC can be <em>the home of personal AI.</em>", "Planning, memory search, routing and checking should run beside the user's files, all day, at no cost per token. A local RTX GPU makes that fast.") + cards(3, [
            ("Built", "Router on NVIDIA's API", "An early command-line router sends prompts to Nemotron models by difficulty and falls back when one is busy."),
            ("In the build", "Local inference", "The app embeds llama.cpp and runs a small open model. A CUDA build exists; RTX release testing is still to come."),
            ("Planned", "Nemotron as chief of staff", "Test Nemotron models as the always-on local planner, tool caller and checker for every mission.")])),
        ("", head("What Inception accelerates", "From a private build to <em>a benchmark worth beating.</em>") + '<div class="split" style="margin-top:2.4rem;align-items:stretch"><div class="box"><small>The goal we are setting</small><h3 style="font-size:2.5rem">100 whole missions, measured</h3><p>Grow our planned 30-task desktop evaluation into 100 end-to-end missions, scored on finished work, wrong actions, time and human corrections. Then publish the results, including the failures.</p></div><div class="box"><small>What we would use first</small>'
             + bullets(["Technical guidance on small tool-calling models and agent inference", "Cloud credits to compare models across the mission benchmark", "Deep Learning Institute training on agents, NIM and inference", "RTX hardware access for tuning local models"]) + "</div></div>"),
        ("", head("Stage and roadmap", "The foundation runs. <em>Now we build the team.</em>", "Private Windows build, not released. No users or revenue yet.") + cards(4, ROADMAP)),
        ("", head("Business model", "Get in early. <em>Pay once.</em>", "People pay for the app that makes their other AI worth more. Toskr adds no AI usage charges of its own.") + f'<div class="g c2">{pricing()}</div>'
         + '<p class="note">Planned pricing. Not on sale yet. First customers: people already paying for more than one AI, solo founders and small teams. Sold directly from asdaledynamics.com.</p>'),
        ("", head("Company and founder", "A nurse who builds <em>AI products.</em>") + '<div class="split" style="margin-top:2.2rem;align-items:start"><div>'
             + "<p style='font-size:1.55rem'>Dylan Asdale, RN, BSN is a registered nurse turned AI builder and the author of <i>The Massive AI Manual</i>. He directs a team of AI tools to build the company's products, which is exactly the job Toskr is meant to do for everyone else.</p><p style='font-size:1.55rem;margin-top:1.3rem'>Nursing shapes the safety model: check first, act carefully, chart everything.</p></div>"
             + facts([("Company", "ASDALE DYNAMICS, LLC, Indiana"), ("Formed", "October 21, 2026"), ("Funding", "Bootstrapped, pre-revenue"), ("Also building", "Sidequest and Orrery (concepts)"), ("Live today", "AI Deal Radar and free AI guides")]).replace("margin-top:2rem", "") + "</div>"),
        ("", f'<div class="k">The mission</div><h1 style="font-size:5.6rem">Give every person<br>the output of <em>a whole team.</em></h1><p class="lead">On their own computer. With the AI they already have. Under their control.</p><p class="lead">{EMAIL} · asdaledynamics.com</p><p class="note">{STATUS} {SMALL}</p>'),
    ]
    return doc("Toskr by Asdale Dynamics, LLC: NVIDIA Inception pitch deck", css(GREEN, 1920, 1080, 21) + SLIDE, p, "Asdale Dynamics, LLC · Toskr"), 1920, 1080

# ---------------------------------------------------------------- 3. company deck
def company():
    items = json.loads((ROOT / "data/items.json").read_text(encoding="utf-8"))
    n = f"{sum(len(v) for k, v in items.items() if k.endswith('builds')) // 100 * 100:,}+"
    concept = lambda k, t, lead, rows, note: ("", head(k, t, lead) + cards(4, rows) + f'<p class="note">{note}</p>')
    p = [
        ("stars", f'''<div class="k">RN-founded AI product company · Avon, Indiana</div><h1>AI should do<br>more than talk.<br><em>We build the more.</em></h1><p class="lead">Asdale Dynamics, LLC · Company overview · {DATE}</p>'''),
        ("", head("What we believe", "The models are already brilliant.<br><em>What's missing is everything around them.</em>") + cards(3, [
            ("Toskr", "Finish the work", "Turn every AI and app a person owns into one team that delivers whole projects."),
            ("Sidequest", "Live the adventure", "Turn a person's real goals into an open-world game worth playing."),
            ("Orrery", "See your whole mind", "Turn everything a person has ever made into a universe they can fly through.")]) + '<p class="note">Toskr is in development. Sidequest and Orrery are concepts with working titles.</p>'),
        ("", f'''<div style="max-width:47rem">{head("The founder", "A nurse who builds<br><em>AI products.</em>")}<p class="lead">Dylan Asdale, RN, BSN is the Founder and Sole Member: a registered nurse turned AI builder.</p>
<p class="lead" style="font-size:1.5rem">He taught himself AI, wrote it all down as <strong>The Massive AI Manual</strong>, and now directs the AI that builds the company's products. Nursing shapes how: check first, act carefully, chart everything.</p><img src="{uri("assets/img/dylan-asdale-signature.webp")}" style="width:20rem;margin-top:2rem"></div>
<img src="{uri("assets/img/dylan-asdale-portrait-960.webp")}" style="position:absolute;right:5.6rem;top:6.5rem;width:29rem;height:36.5rem;object-fit:cover;border-radius:1.4rem;border:1px solid rgba(255,140,198,.4)">'''),
        ("stars", f'''{mark(PINK["a"], 120)}<div class="k" style="margin-top:2rem">Flagship product · In development</div><h1>Toskr<em>.</em></h1><h2 style="margin-top:1.4rem">Every AI you own. <em>One team.</em></h2><p class="lead" style="max-width:66rem">{ONE_LINER}</p>'''),
        ("", f'<div class="split" style="grid-template-columns:.62fr 1.38fr;gap:3rem"><div>{head("Toskr · Signature mission", "A product launch, <em>overnight.</em>")}<p class="lead" style="font-size:1.55rem">Six tools. One shared set of facts. Everything checked before you see it.</p><p class="lead" style="font-size:1.55rem">Nothing goes public until you approve it.</p>{PLAN_NOTE}</div>{mission()}</div>'),
        ("", head("Toskr · What you hand over", "Not chores. <em>Whole jobs.</em>") + cards(3, MISSION_ROWS, "q") + '<p class="note">Missions Toskr is being built to finish.</p>'),
        ("", head("Toskr · Why it is different", "Other AIs want to be your only one.<br>Toskr puts <em>all of them</em> to work.") + cards(4, PILLARS)),
        ("", head("Toskr · Trust", "Autonomy is only useful<br>if you can <em>sleep through it.</em>") + cards(4, TRUST) + f'<p class="lead" style="font-size:1.5rem"><strong>No surprise AI bill.</strong> {BILLING}</p>'),
        ("", head("Toskr · Business model", "Get in early. <em>Pay once.</em>", "First customers: people already paying for more than one AI, solo founders and small teams.") + f'<div class="g c2">{pricing()}</div><p class="note">Planned pricing. Toskr is not on sale yet.</p>'),
        ("", head("Toskr · Stage and roadmap", "The foundation runs. <em>Now we build the team.</em>", "Private Windows build, not released. No users or revenue yet.") + cards(4, ROADMAP)),
        concept("Concept · Working title", "Sidequest. <em>Your life is the open world.</em>", "An AI game master that knows your real goals, your real town and your real week, and turns them into a campaign you want to play.", [
            ("Story", "A campaign about you", "Big goals become seasons with quest lines, turning points and a finale you have to earn."),
            ("World", "Your town is the map", "Real places become locations. Errands, workouts and explorations become quests worth leaving the house for."),
            ("Party", "Co-op for real life", "Friends join your party, take on shared quests and turn up for the boss fight."),
            ("Game master", "Difficulty that adapts", "Hard week? The story bends with you. Deadline coming? It becomes the boss.")], "A concept we plan to build after Toskr. Nothing has launched."),
        concept("Concept · Working title", "Orrery. <em>Everything you've made, as a universe.</em>", "A private AI turns your files, notes, photos and chats into a living galaxy. Ask a question and fly to the answer.", [
            ("Fly", "A lifetime in one sky", "Projects are solar systems, ideas are stars, and related work drifts together on its own."),
            ("Ask", "Answers with a flight path", "Ask anything and the route lights up, source by source, back to the original."),
            ("Rewind", "Travel through time", "Scrub back ten years and watch your interests, projects and ideas form."),
            ("Discover", "Ideas you forgot you had", "It finds the note from 2019 that solves the problem you have today.")], "A concept we plan to build after Toskr, designed to run on the person's own device. Nothing has launched."),
        ("", head("Live today", "Already <em>out in the world.</em>") + cards(3, [
            ("Live tool", "AI Deal Radar", "Hunts for free AI tools, credits and startup programs, filters out spam and expired offers, and refreshes the public page every six hours."),
            ("Free library", "Free guides", "Print-ready manuals on AI tools and AWS, written in plain English."),
            ("Open catalog", f"{n} small projects", "Free tools and experiments built with AI, from FreeRoute Graph to Freebie Finder, at asdaledynamics.com/projects.")])),
        ("", head("Technology", "Personal AI belongs on <em>your own machine.</em>") + cards(3, [
            ("Running privately", "Native and local", "Tauri 2 and a Rust trust kernel, with encrypted memory, app control and an embedded local model."),
            ("Built", "Router on NVIDIA's API", "An early command-line router uses Nemotron models and falls back when one is busy."),
            ("Planned", "Nemotron on RTX", "An always-on local planner and checker. A CUDA build exists; RTX release testing is still to come.")]) + '<p class="note">We are applying to NVIDIA Inception. This is not a claim of partnership or endorsement.</p>'),
        ("stars", f'''<div class="k">The mission</div><h1 style="font-size:5.6rem">Give every person<br>the output of <em>a whole team.</em></h1><p class="lead" style="max-width:66rem">We welcome partners, startup programs and people who want to be first to try Toskr.</p>
<div style="max-width:62rem">{facts([("Email", EMAIL), ("Web", "asdaledynamics.com"), ("Company", "ASDALE DYNAMICS, LLC · Indiana · formed October 2026"), ("Funding", "Bootstrapped, pre-revenue")])}</div><p class="note">{SMALL}</p>'''),
    ]
    return doc("Asdale Dynamics, LLC: company overview", css(PINK, 1920, 1080, 21) + SLIDE, p, "Asdale Dynamics, LLC"), 1920, 1080

CHECK = """()=>[...document.querySelectorAll('section')].flatMap((s,n)=>{const r=s.getBoundingClientRect(),f=s.querySelector('.foot').getBoundingClientRect();
 const bad=[...s.querySelectorAll('h1,h2,h3,p,li,dd,.card,.plan,.box,.ms,.mb,.bar,.tr span,.mr span')].filter(e=>{const q=e.getBoundingClientRect();return q.bottom>f.top-6||q.right>r.right-30||q.top<r.top+20});
 for(const e of s.querySelectorAll('.tr i span')){if(e.getBoundingClientRect().right>e.parentElement.getBoundingClientRect().right+1)bad.push(e)}
 return bad.length?[[n+1,bad[0].className||bad[0].tagName,bad[0].textContent.slice(0,40)]]:[]})"""

def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    bad = False
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome")
        for name, fn in (("toskr-promotional-brief", brief), ("toskr-nvidia-inception-deck", inception), ("asdale-dynamics-pitch-deck", company)):
            html, w, h = fn()
            f = Path(tmp) / f"{name}.html"; f.write_text(html, encoding="utf-8")
            pg = b.new_page(viewport={"width": w, "height": h}); pg.goto(f.as_uri(), wait_until="networkidle"); pg.evaluate("document.fonts.ready")
            broken = pg.evaluate("[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src)")
            over = pg.evaluate(CHECK); bad |= bool(broken or over)
            pg.pdf(path=str(out / f"{name}.pdf"), width=f"{w}px", height=f"{h}px", print_background=True)
            print(name, "| broken images:", broken, "| overflow:", over)
        b.close()
    sys.exit(bad)

if __name__ == "__main__":
    main()
