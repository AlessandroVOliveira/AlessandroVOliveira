"""Generate the static profile assets: contact buttons, section headings,
"Sobre" cards, project cards and stack tiles.

Usage: python profile/build_assets.py
Edit the data lists below and run it again; the README does not need to change
unless you add or remove an item.
"""
import json

from kit import GAP, MONO, MONO_ADVANCE, OUT, SHELL, animate, blend, clip, outline, save, text, typing, wrap

PROMPT = [("alessandro", "user"), ("@", "muted"), ("github", "host"), (":", "muted"), ("~", "path"), ("$ ", "muted")]

# (slug, alt text, command split into (text, token))
SECTIONS = [
    ("sobre", "Sobre", [("whoami", "cmd")]),
    ("projetos", "Projetos", [("ls", "cmd"), (" projetos/", "path")]),
    ("andamento", "Em andamento", [("git", "cmd"), (" branch", "host"), (" --list", "flag"), (" wip", "arg")]),
    ("stack", "Stack", [("cat", "cmd"), (" stack.json", "arg")]),
    ("atividade", "Atividade", [("git", "cmd"), (" log", "host"), (" --stat", "flag")]),
    ("contato", "Contato", [("./", "muted"), ("contato.sh", "user")]),
]

LINKS = [
    ("linkedin", "LinkedIn", "river",
     '<rect x="2.5" y="2.5" width="15" height="15" rx="3"/><path d="M6.5 9v4.8M6.5 6.3v.1M9.8 13.8V9M9.8 11.2c0-1.4.8-2.2 1.9-2.2s1.8.8 1.8 2.2v2.6"/>'),
    ("email", "E-mail", "sunset",
     '<rect x="2.5" y="4" width="15" height="12" rx="2.5"/><path d="M3.2 5.8 10 11l6.8-5.2"/>'),
]

# (slug, accent, illustration, label, [(value, detail), ...])
ABOUT = [
    ("agora", "grass", "terminal", "Agora", [("Suporte ERP + automação com IA", "Acesso Informática · desde 2012")]),
    ("antes", "river", "calendar", "Residência", [("Residente em TIC", "BRISA · sistema de eventos por assinatura")]),
    ("formacao", "dusk", "cap", "Formação", [("Engenharia de Software", "UNIPAMPA · em andamento")]),
    ("idiomas", "sunset", "bubbles", "Idiomas", [("Português", "nativo"), ("Inglês", "intermediário")]),
]

# (slug, accent, illustration, name, description, stack, status)
PROJECTS = [
    ("atendimento", "grass", "chat", "Sistema de Atendimento",
     "Substituiu agenda, planilhas, WhatsApp pessoal e repositório de arquivos por uma plataforma única. Usado todo dia por 20 técnicos.",
     "FastAPI · React 19 · PostgreSQL · Docker", "Privado · em produção"),
    ("docsender", "sunset", "send", "DocSender",
     "Envia notas fiscais, boletos e outros documentos gerados por ERPs legados direto para o WhatsApp do cliente, sem envio manual.",
     "Node.js · Evolution API", None),
    ("cloudwalk-helper", "river", "rag", "CloudWalk Helper",
     "Chatbot RAG que responde sobre produtos e operações a partir de uma base de documentos própria. Roda com modelo local, sem API paga.",
     "Python · LangChain · ChromaDB · Ollama", None),
    ("ai-po", "wine", "kanban", "AI-PO",
     "Gera histórias de usuário, critérios de aceite e backlog com LLMs, reduzindo o tempo de documentação do time. Software com registro.",
     "Python · LLMs · Engenharia de Prompts", None),
    ("fileblocks", "dusk", "graph", "Fileblocks",
     "Extensão do VS Code que mostra e edita JSON, YAML, TOML, XML e HTML como um grafo de nós, com validação por JSON Schema, XSD e DTD.",
     "TypeScript · VS Code API", None),
    ("system-design-inc", "wheat", "servers", "System Design Inc",
     "Jogo para ensinar e melhorar a prática de system design.",
     "JavaScript", "Privado"),
]

# Logo paths from Simple Icons (CC0), 24x24. Accent None means plain text colour.
ICONS = json.loads((OUT / "icons.json").read_text(encoding="utf-8"))
STACK = [
    ("python", "Python", "river"), ("fastapi", "FastAPI", "grass"), ("javascript", "JavaScript", "wheat"),
    ("typescript", "TypeScript", "river"), ("react", "React", "dusk"), ("nodedotjs", "Node.js", "grass"),
    ("postgresql", "PostgreSQL", "river"), ("microsoftsqlserver", "SQL Server", "wine"),
    ("mysql", "MySQL", "wheat"), ("sqlalchemy", "SQLAlchemy", "sunset"), ("docker", "Docker", "river"),
    ("git", "Git", "sunset"), ("langchain", "LangChain", "grass"), ("ollama", "Ollama", None),
    ("claude", "Claude", "sunset"), ("githubcopilot", "Copilot", None),
]


# ---------------------------------------------------------------- headings

def section(index, slug, alt, command):
    size = 18
    prompt = [(f"{index:02d} ", "muted"), *PROMPT]
    prompt_len = sum(len(c) for c, _ in prompt)
    cmd_len = sum(len(c) for c, _ in command)
    prompt_w = prompt_len * size * MONO_ADVANCE
    width = round((prompt_len + cmd_len + 1.5) * size * MONO_ADVANCE)
    height = 30

    def draw(t):
        c = SHELL[t["name"]]
        spans = "".join(f'<tspan fill="{c[tok]}" font-weight="{600 if tok == "user" else 400}">{s}</tspan>'
                        for s, tok in prompt)
        parts = [(s, c[tok], 700 if tok in ("cmd", "user") else 400) for s, tok in command]
        return (f'<text x="0" y="21" font-family="{MONO}" font-size="{size}" textLength="{prompt_w:.1f}" '
                f'xml:space="preserve">{spans}</text>'
                + typing(round(prompt_w, 1), 21, parts, size, c["user"]))

    save(f"section-{slug}", width, height, f"{alt}: {''.join(s for s, _ in command)}", draw)
    return width


# ---------------------------------------------------------------- buttons

def link(slug, label, accent, icon):
    width, height = 412, 52

    def draw(t):
        ink, tint = t[accent]
        return "\n".join([
            outline(width, height, t),
            f'<rect x="10" y="10" width="32" height="32" rx="8" fill="{tint}"/>',
            f'<g transform="translate(16 16)" fill="none" stroke="{ink}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round">{icon}</g>',
            text(56, 31, label, 15, t["text"], weight=600),
            f'<path d="M{width - 27} 31l9-9m-7.5 0h7.5v7.5" fill="none" stroke="{t["muted"]}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round"/>',
        ])

    save(f"link-{slug}", width, height + GAP, label, draw)


# ---------------------------------------------------------------- small illustrations (96 x 112 panel)

def mini(kind, ink, tint):
    soft = blend(tint, ink, .35)
    if kind == "terminal":
        # A terminal window whose last line keeps running, and a turning gear: automation.
        return animate(".run{animation:run 3s steps(4) infinite}.gear{animation:turn 6s linear infinite;transform-box:fill-box;transform-origin:center}",
                       "@keyframes run{0%{clip-path:inset(0 100% 0 0)}70%,100%{clip-path:inset(0 0 0 0)}}@keyframes turn{to{transform:rotate(360deg)}}") + (
            f'<rect x="16" y="30" width="60" height="46" rx="6" fill="none" stroke="{ink}" stroke-width="2"/>'
            f'<path d="M16 40h60" stroke="{ink}" stroke-width="2"/>'
            f'<path d="M24 50l5 4-5 4" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<rect class="run" x="33" y="56" width="26" height="3" rx="1.5" fill="{ink}"/>'
            f'<rect x="24" y="66" width="36" height="3" rx="1.5" fill="{soft}"/>'
            f'<g class="gear"><circle cx="72" cy="76" r="9" fill="{tint}" stroke="{ink}" stroke-width="2" stroke-dasharray="4 3"/>'
            f'<circle cx="72" cy="76" r="3" fill="{ink}"/></g>')
    if kind == "calendar":
        # A monthly calendar where a recurring event keeps getting confirmed.
        cells = "".join(f'<rect x="{24 + col * 12}" y="{50 + row * 10}" width="8" height="6" rx="1.5" fill="{soft}"/>'
                        for row in range(3) for col in range(4))
        return animate(".tick{animation:tick 3.2s ease-in-out infinite}",
                       "@keyframes tick{0%,15%{stroke-dashoffset:22}45%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:22}}") + (
            f'<rect x="18" y="32" width="58" height="50" rx="6" fill="none" stroke="{ink}" stroke-width="2"/>'
            f'<path d="M18 43h58M32 27v9M62 27v9" stroke="{ink}" stroke-width="2" stroke-linecap="round"/>{cells}'
            f'<rect x="48" y="60" width="8" height="6" rx="1.5" fill="{ink}"/>'
            f'<circle cx="72" cy="78" r="10" fill="{tint}" stroke="{ink}" stroke-width="2"/>'
            f'<path class="tick" d="M67 78l3.5 3.5 6.5-7" fill="none" stroke="{ink}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="22"/>')
    if kind == "cap":
        # Graduation cap floating over a stack of books.
        return animate(".float{animation:float 3.4s ease-in-out infinite alternate}",
                       "@keyframes float{to{transform:translateY(-5px)}}") + (
            f'<rect x="22" y="70" width="52" height="8" rx="2" fill="{soft}"/>'
            f'<rect x="26" y="62" width="46" height="8" rx="2" fill="none" stroke="{ink}" stroke-width="2"/>'
            f'<g class="float"><path d="M48 28 76 40 48 52 20 40Z" fill="{ink}"/>'
            f'<path d="M34 46v8c0 3 6 6 14 6s14-3 14-6v-8" fill="none" stroke="{ink}" stroke-width="2"/>'
            f'<path d="M72 42v12" stroke="{ink}" stroke-width="2" stroke-linecap="round"/><circle cx="72" cy="56" r="2.5" fill="{ink}"/></g>')
    if kind == "bubbles":
        # Two speech bubbles taking turns.
        return animate(".pt{animation:pt 4s ease-in-out infinite}.en{animation:pt 4s ease-in-out -2s infinite}",
                       "@keyframes pt{0%,45%{opacity:1;transform:none}55%,95%{opacity:.35;transform:translateY(2px)}}") + (
            f'<g class="pt"><path d="M14 30h40a6 6 0 0 1 6 6v18a6 6 0 0 1-6 6H30l-8 7v-7h-2a6 6 0 0 1-6-6V36a6 6 0 0 1 6-6Z" fill="{ink}"/>'
            f'{text(37, 50, "pt", 14, tint, font=MONO, weight=700, anchor="middle")}</g>'
            f'<g class="en"><path d="M42 58h36a6 6 0 0 1 6 6v14a6 6 0 0 1-6 6h-2v6l-8-6H42a6 6 0 0 1-6-6V64a6 6 0 0 1 6-6Z" '
            f'fill="{tint}" stroke="{ink}" stroke-width="2"/>'
            f'{text(60, 76, "en", 14, ink, font=MONO, weight=700, anchor="middle")}</g>')
    raise ValueError(kind)


def about(slug, accent, kind, label, columns):
    width, height, side = 412, 112, 96

    def draw(t):
        ink, tint = t[accent]
        size, offsets = (17, (0,)) if len(columns) == 1 else (17, (0, 132))
        return "\n".join([
            clip(width, height),
            f'<g clip-path="url(#c)"><rect width="{side}" height="{height}" fill="{tint}"/>{mini(kind, ink, tint)}</g>',
            outline(width, height, t),
            text(side + 20, 35, label, 14, ink, weight=600),
            *(text(side + 20 + o, 63, v, size, t["text"], weight=600) for o, (v, _) in zip(offsets, columns)),
            *(text(side + 20 + o, 86, d, 14, t["muted"]) for o, (_, d) in zip(offsets, columns)),
        ])

    facts = ", ".join(f"{v} ({d})" for v, d in columns)
    save(f"sobre-{slug}", width, height + GAP, f"{label}: {facts}", draw)


# ---------------------------------------------------------------- project art (412 x 150)

ART_H = 150


def art(kind, t, ink, tint):
    soft = blend(tint, ink, .3)
    mid = blend(tint, ink, .55)
    paper = "#ffffff" if t["name"] == "light" else blend(tint, "#000000", .25)
    ease = "cubic-bezier(.23,1,.32,1)"

    def stagger(name, count, seconds, hidden, step=10, leave=82):
        rules = f".{name}{{animation:{seconds}s {ease} infinite both}}"
        frames = ""
        for i in range(count):
            s = 4 + i * step
            rules += f".{name}{i}{{animation-name:{name}{i}}}"
            frames += (f"@keyframes {name}{i}{{0%,{s}%{{opacity:0;transform:{hidden}}}{s + 7}%,{leave}%"
                       f"{{opacity:1;transform:none}}{leave + 6}%,100%{{opacity:0}}}}")
        return animate(rules, frames)

    if kind == "chat":
        # Service desk: ticket list on the left, live conversation on the right.
        tickets = "".join(
            f'<rect x="104" y="{46 + i * 22}" width="70" height="16" rx="4" fill="{paper if i else ink}"/>'
            f'<circle cx="113" cy="{54 + i * 22}" r="3.5" fill="{tint if i == 0 else mid}"/>'
            f'<rect x="121" y="{52 + i * 22}" width="{40 - i * 6}" height="4" rx="2" fill="{tint if i == 0 else soft}"/>'
            for i in range(4))
        msgs = [(188, 50, 92, ink), (228, 72, 82, paper), (188, 94, 64, ink), (240, 116, 70, paper)]
        bubbles = "".join(f'<rect class="b b{i}" x="{x}" y="{y}" width="{w}" height="14" rx="7" fill="{f}"/>'
                          for i, (x, y, w, f) in enumerate(msgs))
        return stagger("b", 4, 7, "translateY(6px)", step=12) + (
            f'<rect x="96" y="26" width="220" height="112" rx="8" fill="{soft}" fill-opacity=".45" stroke="{ink}" stroke-width="1.5"/>'
            f'<circle cx="108" cy="36" r="3" fill="{ink}"/><circle cx="118" cy="36" r="3" fill="{mid}"/><circle cx="128" cy="36" r="3" fill="{mid}"/>'
            f'{tickets}<path d="M182 44v90" stroke="{mid}" stroke-width="1"/>{bubbles}')
    if kind == "send":
        # A document leaves the ERP and lands as a WhatsApp message on the phone.
        return animate(
            f".doc{{animation:fly 4.5s {ease} infinite both}}.msg{{animation:msg 4.5s ease-out infinite both}}",
            "@keyframes fly{0%,8%{opacity:0;transform:translate(0,8px)}18%{opacity:1;transform:none}"
            "48%{opacity:1;transform:translate(118px,-6px) scale(.6)}56%,100%{opacity:0;transform:translate(130px,-6px) scale(.5)}}"
            "@keyframes msg{0%,52%{opacity:0;transform:translateY(6px)}62%,92%{opacity:1;transform:none}100%{opacity:0}}") + (
            # ERP box
            f'<rect x="70" y="48" width="78" height="64" rx="8" fill="{paper}" stroke="{ink}" stroke-width="1.5"/>'
            f'{text(109, 70, "ERP", 13, ink, font=MONO, weight=700, anchor="middle")}'
            f'<rect x="84" y="80" width="50" height="4" rx="2" fill="{soft}"/><rect x="84" y="90" width="36" height="4" rx="2" fill="{soft}"/>'
            # path
            f'<path d="M156 80h96" stroke="{mid}" stroke-width="1.5" stroke-dasharray="3 5"/>'
            f'<g class="doc"><g transform="translate(158 54)"><path d="M0 0h24l8 8v34H0Z" fill="{paper}" stroke="{ink}" stroke-width="1.5"/>'
            f'<path d="M6 16h20M6 23h20M6 30h12" stroke="{mid}" stroke-width="2" stroke-linecap="round"/></g></g>'
            # phone
            f'<rect x="262" y="24" width="72" height="120" rx="12" fill="{paper}" stroke="{ink}" stroke-width="1.5"/>'
            f'<rect x="286" y="31" width="24" height="4" rx="2" fill="{soft}"/>'
            f'<rect x="270" y="46" width="44" height="14" rx="7" fill="{soft}"/>'
            f'<g class="msg"><rect x="278" y="68" width="48" height="34" rx="7" fill="{ink}"/>'
            f'<path d="M286 76h12l4 4v14h-16Z" fill="{tint}"/>'
            f'<path d="M306 92l3 3 6-6M311 92l3 3 6-6" fill="none" stroke="{tint}" stroke-width="1.6" stroke-linecap="round"/></g>')
    if kind == "rag":
        # Documents become vectors, the closest ones light up and feed the answer.
        docs = "".join(f'<g transform="translate({60 + i * 8} {40 + i * 8})"><path d="M0 0h34l10 10v46H0Z" fill="{paper}" stroke="{ink}" stroke-width="1.5"/>'
                       f'<path d="M7 18h28M7 26h28M7 34h18" stroke="{soft}" stroke-width="2.5" stroke-linecap="round"/></g>' for i in range(3))
        dots = [(160, 50), (178, 72), (150, 92), (196, 100), (212, 58), (186, 120), (226, 86)]
        hot = {1, 4, 6}
        pts = "".join(f'<circle class="{"hot h" + str(i) if i in hot else ""}" cx="{x}" cy="{y}" r="5" fill="{ink if i in hot else mid}"/>'
                      for i, (x, y) in enumerate(dots))
        rules = ".hot{animation:hot 4s ease-in-out infinite}" + "".join(f".h{i}{{animation-delay:{n * .25}s}}" for n, i in enumerate(sorted(hot)))
        return animate(rules + ".ans{animation:ans 4s ease-out infinite both}",
                       f"@keyframes hot{{0%,100%{{fill:{mid}}}30%,80%{{fill:{ink}}}}}"
                       "@keyframes ans{0%,35%{opacity:0;transform:translateY(5px)}50%,90%{opacity:1;transform:none}100%{opacity:0}}") + (
            f'{docs}<path d="M126 82h18" stroke="{mid}" stroke-width="1.5" stroke-dasharray="3 4"/>{pts}'
            f'<path d="M240 82h18" stroke="{mid}" stroke-width="1.5" stroke-dasharray="3 4"/>'
            f'<g class="ans"><path d="M266 52h70a8 8 0 0 1 8 8v36a8 8 0 0 1-8 8h-48l-12 10v-10h-10a8 8 0 0 1-8-8V60a8 8 0 0 1 8-8Z" fill="{ink}"/>'
            f'<rect x="272" y="66" width="58" height="4" rx="2" fill="{tint}"/><rect x="272" y="76" width="48" height="4" rx="2" fill="{tint}"/>'
            f'<rect x="272" y="86" width="34" height="4" rx="2" fill="{tint}"/></g>')
    if kind == "kanban":
        # A backlog filling itself: stories drop into the columns, a spark marks the AI.
        cols = "".join(f'<rect x="{96 + i * 76}" y="28" width="68" height="110" rx="7" fill="{soft}" fill-opacity=".5"/>'
                       f'<rect x="{104 + i * 76}" y="36" width="{30 + i * 6}" height="5" rx="2.5" fill="{ink}"/>' for i in range(3))
        cards = [(0, 0), (0, 1), (1, 0), (0, 2), (1, 1), (2, 0)]
        drawn = "".join(f'<g class="k k{n}"><rect x="{102 + c * 76}" y="{50 + r * 28}" width="56" height="22" rx="4" fill="{paper}" stroke="{mid}"/>'
                        f'<rect x="{108 + c * 76}" y="{57 + r * 28}" width="{36 - r * 6}" height="3" rx="1.5" fill="{ink}"/>'
                        f'<rect x="{108 + c * 76}" y="{64 + r * 28}" width="24" height="3" rx="1.5" fill="{soft}"/></g>'
                        for n, (c, r) in enumerate(cards))
        return stagger("k", 6, 8, "translateY(-8px)", step=8) + animate(
            ".spark{animation:spark 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}",
            "@keyframes spark{50%{transform:scale(.6) rotate(45deg)}}") + (
            f'{cols}{drawn}<path class="spark" d="M330 22c1.5 7 3.5 9 10 10-6.5 1-8.5 3-10 10-1.5-7-3.5-9-10-10 6.5-1 8.5-3 10-10Z" fill="{ink}"/>')
    if kind == "graph":
        # A JSON file as a graph of nodes; the edges carry a pulse.
        nodes = [(70, 60, "{ }", 54), (170, 34, "name", 66), (170, 82, "deps", 66), (280, 62, "react", 62), (280, 108, "vite", 56)]
        edges = [((124, 74), (170, 48)), ((124, 74), (170, 96)), ((236, 96), (280, 76)), ((236, 96), (280, 122))]
        lines = "".join(f'<path class="e" d="M{a[0]} {a[1]}C{a[0] + 26} {a[1]} {b[0] - 26} {b[1]} {b[0]} {b[1]}" fill="none" '
                        f'stroke="{ink}" stroke-width="1.6" stroke-dasharray="4 4"/>' for a, b in edges)
        boxes = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="28" rx="6" fill="{ink if i == 0 else paper}" stroke="{ink}" stroke-width="1.5"/>'
                        f'{text(x + w / 2, y + 19, label, 13, tint if i == 0 else ink, font=MONO, weight=600, anchor="middle")}'
                        for i, (x, y, label, w) in enumerate(nodes))
        return animate(".e{animation:flow 1.4s linear infinite}", "@keyframes flow{to{stroke-dashoffset:-16}}") + lines + boxes
    if kind == "servers":
        # Requests flow through a load balancer to three servers.
        racks = "".join(f'<rect x="258" y="{30 + i * 38}" width="76" height="28" rx="5" fill="{paper}" stroke="{ink}" stroke-width="1.5"/>'
                        f'<circle class="led l{i}" cx="270" cy="{44 + i * 38}" r="3.5" fill="{ink}"/>'
                        f'<rect x="280" y="{42 + i * 38}" width="42" height="4" rx="2" fill="{soft}"/>' for i in range(3))
        wires = "".join(f'<path id="w{i}" d="M196 82C226 82 228 {44 + i * 38} 258 {44 + i * 38}" fill="none" stroke="{mid}" stroke-width="1.5"/>'
                        for i in range(3))
        packets = "".join(f'<circle class="p p{i}" r="4" fill="{ink}" cx="0" cy="0" opacity="0" style="offset-path:path(\'M196 82C226 82 228 {44 + i * 38} 258 {44 + i * 38}\')"/>'
                          for i in range(3))
        return animate(".p{animation:go 2.1s ease-in infinite both}.p1{animation-delay:.7s}.p2{animation-delay:1.4s}"
                       ".led{animation:led 2.1s steps(1) infinite}.l1{animation-delay:.7s}.l2{animation-delay:1.4s}",
                       "@keyframes go{0%{offset-distance:0%;opacity:0}10%{opacity:1}90%{opacity:1}100%{offset-distance:100%;opacity:0}}"
                       "@keyframes led{0%,85%{opacity:.35}86%,100%{opacity:1}}") + (
            f'<path d="M78 82h64" stroke="{mid}" stroke-width="1.5" stroke-dasharray="3 4"/>'
            f'<circle cx="70" cy="82" r="12" fill="{ink}"/><path d="M64 82h12M70 76v12" stroke="{tint}" stroke-width="2" stroke-linecap="round"/>'
            f'<rect x="142" y="64" width="54" height="36" rx="8" fill="{ink}"/>'
            f'{text(169, 87, "LB", 14, tint, font=MONO, weight=700, anchor="middle")}{wires}{racks}{packets}')
    raise ValueError(kind)


def project(slug, accent, kind, name, description, stack, status):
    width, height = 412, 324

    def draw(t):
        ink, tint = t[accent]
        return "\n".join([
            clip(width, height),
            f'<g clip-path="url(#c)"><rect width="{width}" height="{ART_H}" fill="{tint}"/>{art(kind, t, ink, tint)}</g>',
            outline(width, height, t),
            text(24, 182, name, 20, t["text"], weight=600, spacing="-0.2"),
            text(width - 24, 181, status, 13, t["muted"], anchor="end") if status else "",
            *(text(24, 210 + i * 22, line, 15, t["muted"]) for i, line in enumerate(wrap(description, 48))),
            text(24, height - 22, stack, 14, ink, font=MONO),
        ])

    save(f"projeto-{slug}", width, height + GAP, f"{name}. {description} {stack}", draw)


# ---------------------------------------------------------------- stack tiles

def tile(index, slug, label, accent):
    width, height = 100, 92

    def draw(t):
        ink = t[accent][0] if accent else t["text"]
        # Tiles share one clock with a per-tile delay, so a small wave runs across the grid.
        wave = animate(f".logo{{animation:hop 8s ease-in-out {index * .12:.2f}s infinite}}",
                       "@keyframes hop{0%,12%,100%{transform:none}6%{transform:translateY(-4px)}}")
        return "\n".join([
            wave, outline(width, height, t),
            f'<g class="logo"><path transform="translate(34 18) scale(1.3333)" fill="{ink}" d="{ICONS[slug]}"/></g>',
            text(width / 2, 74, label, 13, t["muted"], anchor="middle", weight=500),
        ])

    save(f"stack-{slug}", width, height + GAP, label, draw)


if __name__ == "__main__":
    widths = {slug: section(i, slug, alt, cmd) for i, (slug, alt, cmd) in enumerate(SECTIONS, 1)}
    for item in LINKS:
        link(*item)
    for item in ABOUT:
        about(*item)
    for item in PROJECTS:
        project(*item)
    for i, item in enumerate(STACK):
        tile(i, *item)
    print("section widths:", widths)
