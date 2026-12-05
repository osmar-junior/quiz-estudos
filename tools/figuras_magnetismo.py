"""Gera os esquemas de Magnetismo (img/*.svg) e confere os sentidos por produto vetorial."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from figuras_ondas import ESTILO as BASE, letra, num, seta, IMG

ESTILO = BASE.replace("</style>", """  .fig .campo { stroke: var(--fig-seta, #6B6788); stroke-width: 1.6; fill: none; }
    .fig .pcampo { fill: var(--fig-seta, #6B6788); }
    .fig .polN { fill: var(--fig-art, #F6CFD3); stroke: var(--fig-art-borda, #C23B3B); stroke-width: 2; }
    .fig .polS { fill: var(--fig-ven, #CFE0FA); stroke: var(--fig-ven-borda, #2C68C9); stroke-width: 2; }
    .fig .tN { fill: var(--fig-art-borda, #C23B3B); font: 800 18px system-ui, sans-serif; text-anchor: middle; dominant-baseline: central; }
    .fig .tS { fill: var(--fig-ven-borda, #2C68C9); font: 800 18px system-ui, sans-serif; text-anchor: middle; dominant-baseline: central; }
    .fig .cor { stroke: var(--fig-golgi-borda, #A8731F); stroke-width: 3; fill: none; stroke-linecap: round; }
    .fig .pcor { fill: var(--fig-golgi-borda, #A8731F); }
    .fig .tcor { fill: var(--fig-golgi-borda, #A8731F); font: italic 700 16px system-ui, sans-serif; text-anchor: middle; dominant-baseline: central; }
    .fig .vel { stroke: var(--fig-ven-borda, #2C68C9); stroke-width: 3; fill: none; stroke-linecap: round; }
    .fig .pvel { fill: var(--fig-ven-borda, #2C68C9); }
    .fig .tvel { fill: var(--fig-ven-borda, #2C68C9); font: italic 700 16px system-ui, sans-serif; text-anchor: middle; dominant-baseline: central; }
    .fig .marca { stroke: var(--fig-seta, #6B6788); stroke-width: 1.5; fill: none; }
    .fig .pmarca { fill: var(--fig-seta, #6B6788); }
    .fig .carga { stroke-width: 2.2; }
    .fig .terra { fill: var(--fig-amb, #DDF0E6); stroke: var(--fig-linha, #1C1838); stroke-width: 2; }
  </style>""")

def svg(nome, w, h, corpo):
    (IMG / f"{nome}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" class="fig fig-{nome}" role="img">\n  {ESTILO}\n{corpo}\n</svg>\n', encoding="utf-8")

def flecha(x1, y1, x2, y2, cls, pcls, L=11, W=5.5):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - L * math.cos(a), y2 - L * math.sin(a)
    p1 = (bx + W * math.sin(a), by - W * math.cos(a)); p2 = (bx - W * math.sin(a), by + W * math.cos(a))
    return (f'  <line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}"/>'
            f'<path class="{pcls}" d="M{x2:.1f} {y2:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z"/>')

def ponta_em(x, y, ang, pcls, L=10, W=5):
    bx, by = x - L * math.cos(ang), y - L * math.sin(ang)
    p1 = (bx + W * math.sin(ang), by - W * math.cos(ang)); p2 = (bx - W * math.sin(ang), by + W * math.cos(ang))
    return f'<path class="{pcls}" d="M{x:.1f} {y:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z"/>'

def entra(x, y, r=7):   # ⊗ campo entrando no plano
    d = r * 0.62
    return f'  <circle class="marca" cx="{x}" cy="{y}" r="{r}"/><path class="marca" d="M{x-d:.1f} {y-d:.1f} L{x+d:.1f} {y+d:.1f} M{x-d:.1f} {y+d:.1f} L{x+d:.1f} {y-d:.1f}"/>'
def sai(x, y, r=7):     # ⊙ campo saindo do plano
    return f'  <circle class="marca" cx="{x}" cy="{y}" r="{r}"/><circle class="pmarca" cx="{x}" cy="{y}" r="2.2"/>'

def grade(x0, y0, x1, y1, passo, fn, livre=None):
    out = []
    y = y0
    while y <= y1:
        x = x0
        while x <= x1:
            if not (livre and any(x0_ <= x <= x1_ and y0_ <= y <= y1_ for x0_, y0_, x1_, y1_ in livre)):
                out.append(fn(x, y))
            x += passo
        y += passo
    return "\n".join(out)

def carga(x, y, sinal):
    cls = "polN" if sinal > 0 else "polS"
    t = "+" if sinal > 0 else "−"
    tc = "tN" if sinal > 0 else "tS"
    return f'  <circle class="{cls} carga" cx="{x}" cy="{y}" r="13"/><text class="{tc}" x="{x}" y="{y + 0.5}">{t}</text>'

def ima(x, y, w, h, n_esq=True):
    meio = x + w / 2
    a, b = ("polN", "polS") if n_esq else ("polS", "polN")
    ta, tb = ("N", "S") if n_esq else ("S", "N")
    ca, cb = ("tN", "tS") if n_esq else ("tS", "tN")
    return (f'  <rect class="{a}" x="{x}" y="{y}" width="{w/2}" height="{h}" rx="3"/><rect class="{b}" x="{meio}" y="{y}" width="{w/2}" height="{h}" rx="3"/>'
            f'<text class="{ca}" x="{x + w/4}" y="{y + h/2}">{ta}</text><text class="{cb}" x="{meio + w/4}" y="{y + h/2}">{tb}</text>')

def linha_campo(pts, frac=0.5, vista=None):
    """Polilinha de campo com uma ponta de seta no ponto frac do comprimento
    (se houver vista, no trecho inicial visível)."""
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    if vista:
        k = 0
        while k < len(pts) and vista[0] < pts[k][0] < vista[2] and vista[1] < pts[k][1] < vista[3]: k += 1
        if k < len(pts):
            seta_pts = pts[:max(k, 3)]
            d_full = d
            sub = linha_campo(seta_pts, frac)
            return f'  <path class="campo" d="{d_full}"/>' + sub[sub.index("<path class=\"pcampo"):]
    
    comp = [0]
    for i in range(1, len(pts)):
        comp.append(comp[-1] + math.dist(pts[i - 1], pts[i]))
    alvo = comp[-1] * frac
    i = next(k for k in range(1, len(pts)) if comp[k] >= alvo)
    ang = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
    return f'  <path class="campo" d="{d}"/>' + ponta_em(pts[i][0], pts[i][1], ang, "pcampo")

# ---------------------------------------------------------------- 1. ímã e linhas de campo
def tracar(px, py, cargas, caixa, alvo, passo=2.0, maxn=4000):
    pts = [(px, py)]
    for _ in range(maxn):
        ex = ey = 0
        for qx, qy, q in cargas:
            dx, dy = px - qx, py - qy; r3 = (dx * dx + dy * dy) ** 1.5
            ex += q * dx / r3; ey += q * dy / r3
        n = math.hypot(ex, ey)
        px += passo * ex / n; py += passo * ey / n
        pts.append((px, py))
        if not (caixa[0] < px < caixa[2] and caixa[1] < py < caixa[3]): break
        if math.dist((px, py), alvo) < 16: break
    return pts

cx, cy = 280, 150
N, S = (cx - 64, cy), (cx + 64, cy)
cargas = [(N[0], N[1], 1), (S[0], S[1], -1)]
c = []
for ang in (55, 85, 115, 150, 180, 210, 245, 275, 305):
    a = math.radians(ang)
    pts = tracar(N[0] + 17 * math.cos(a), N[1] - 17 * math.sin(a), cargas, (-1500, -1500, 2000, 1800), S, 2.0, 30000)
    pts = [p for p in pts if -40 < p[0] < 600 and -40 < p[1] < 340] if ang == 180 else pts
    c.append(linha_campo(pts, 0.5 if ang not in (180,) else 0.6, (0, 0, 560, 300)))
c.append(ima(cx - 80, cy - 17, 160, 34))
c.append(num(118, 150, "1")); c.append(num(280, 104, "2")); c.append(num(280, 30, "3")); c.append(num(442, 150, "4"))
svg("ima-linhas", 560, 300, "\n".join(c))

# ---------------------------------------------------------------- 2. ímã partido
c = [ima(60, 50, 200, 40)]
c.append('  <line class="trac" x1="160" y1="34" x2="160" y2="106" style="stroke-width:2"/>')
c.append(flecha(290, 70, 330, 70, "lin", "ponta"))
c.append('  <rect class="polN" x="360" y="50" width="50" height="40" rx="3"/><text class="tN" x="385" y="70">N</text>')
c.append('  <rect x="410" y="50" width="50" height="40" rx="3" style="fill:var(--fig-orgao,#F4F2FA);stroke:var(--fig-linha,#1C1838);stroke-width:2"/>')
c.append('  <rect x="480" y="50" width="50" height="40" rx="3" style="fill:var(--fig-orgao,#F4F2FA);stroke:var(--fig-linha,#1C1838);stroke-width:2"/>')
c.append('  <rect class="polS" x="530" y="50" width="50" height="40" rx="3"/><text class="tS" x="555" y="70">S</text>')
c.append('  <text class="rot" x="435" y="70" style="font-weight:800;font-size:18px;dominant-baseline:central">X</text>')
c.append('  <text class="rot" x="505" y="70" style="font-weight:800;font-size:18px;dominant-baseline:central">Y</text>')
c.append('  <text class="rot" x="160" y="124">corte</text>')
svg("ima-partido", 600, 136, "\n".join(c))

# ---------------------------------------------------------------- 3. Terra
c = []
T0, R, tilt = (230, 190), 92, math.radians(12)
def rot(x, y):  # x,y no referencial do eixo magnético (y para cima), devolve tela
    xr = x * math.cos(tilt) + y * math.sin(tilt); yr = -x * math.sin(tilt) + y * math.cos(tilt)
    return T0[0] + xr, T0[1] - yr
for L in (1.45, 2.1):
    for lado in (1, -1):
        th0 = math.asin(math.sqrt(1 / L))
        pts = []
        for k in range(0, 121):
            th = th0 + (math.pi - 2 * th0) * k / 120
            r = L * R * math.sin(th) ** 2
            pts.append(rot(lado * r * math.sin(th), r * math.cos(th)))
        pts.reverse()  # do hemisfério sul magnético-geográfico para o norte: campo "sobe"
        c.append(linha_campo(pts, 0.5))
c.append(f'  <circle class="terra" cx="{T0[0]}" cy="{T0[1]}" r="{R}"/>')
c.append(f'  <line class="trac" x1="{T0[0]}" y1="{T0[1] - R - 52}" x2="{T0[0]}" y2="{T0[1] + R + 40}"/>')
p1, p2 = rot(0, R * 0.62), rot(0, -R * 0.62)
c.append(f'  <line class="lin" x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" style="stroke-width:5;stroke:var(--fig-seta,#6B6788)"/>')
pp, qq = rot(0, R * 0.74), rot(0, -R * 0.74)
c.append(f'  <text class="rot" x="{pp[0] + 14:.0f}" y="{pp[1]:.0f}" style="font-weight:800;font-size:17px;dominant-baseline:central">P</text>')
c.append(f'  <text class="rot" x="{qq[0] - 14:.0f}" y="{qq[1]:.0f}" style="font-weight:800;font-size:17px;dominant-baseline:central">Q</text>')
ext = rot(0, R + 52)
c.append(f'  <line class="trac" x1="{T0[0]}" y1="{T0[1]}" x2="{ext[0]:.1f}" y2="{ext[1]:.1f}"/>')
c.append(f'  <path class="lin" d="M{T0[0]} {T0[1] - R - 30} A30 30 0 0 1 {rot(0, R + 30)[0]:.1f} {rot(0, R + 30)[1]:.1f}" style="stroke-width:1.5" transform="translate(0 0)"/>')
c.append(f'  <text class="rot" x="{T0[0] + 10}" y="{T0[1] - R - 36}" style="font-style:italic">α</text>')
c.append(f'  <text class="rotp" x="{T0[0]}" y="{T0[1] - R - 60}">Norte geográfico</text>')
c.append(f'  <text class="rotp" x="{T0[0]}" y="{T0[1] + R + 56}">Sul geográfico</text>')
# bússola sobre a superfície, no equador, lado direito
bx, by = T0[0] + R + 140, T0[1]
c.append(f'  <circle cx="{bx}" cy="{by}" r="22" style="fill:var(--fig-num-fundo,#fff);stroke:var(--fig-linha,#1C1838);stroke-width:2"/>')
c.append(f'  <path d="M{bx} {by - 17} L{bx + 6} {by} L{bx - 6} {by} Z" style="fill:var(--fig-art-borda,#C23B3B)"/><path d="M{bx} {by + 17} L{bx + 6} {by} L{bx - 6} {by} Z" style="fill:var(--fig-ven-borda,#2C68C9)"/>')
c.append(f'  <text class="rotp" x="{bx}" y="{by + 40}">bússola</text>')
svg("terra-campo", 500, 360, "\n".join(c))

# ---------------------------------------------------------------- 4. fio perpendicular ao papel, corrente saindo
c = []
F = (200, 140)
c.append(f'  <circle cx="{F[0]}" cy="{F[1]}" r="16" style="fill:var(--fig-golgi,#F2C47F);stroke:var(--fig-golgi-borda,#A8731F);stroke-width:2.5"/><circle cx="{F[0]}" cy="{F[1]}" r="4.5" class="pcor"/>')
c.append(f'  <text class="tcor" x="{F[0] + 26}" y="{F[1] - 18}">i</text>')
for (x, y, t) in ((200, 70, "1"), (270, 140, "2"), (200, 210, "3"), (130, 140, "4"), (340, 140, "5")):
    c.append(f'  <circle cx="{x}" cy="{y}" r="3.5" class="ponta"/>'); 
    c.append(num(x + (0 if t in "13" else 0), y + (-22 if t in "1" else 22 if t in "3" else -22), t))
c.append('  <line class="trac" x1="216" y1="140" x2="266" y2="140"/><text class="rotp" x="241" y="160">d</text>')
c.append('  <line class="trac" x1="274" y1="140" x2="336" y2="140"/><text class="rotp" x="305" y="160">d</text>')
svg("fio-pontos", 400, 260, "\n".join(c))

# ---------------------------------------------------------------- 5. fio no plano do papel
c = ['  <line class="cor" x1="40" y1="100" x2="440" y2="100" style="stroke-width:4"/>']
c.append(flecha(210, 100, 270, 100, "cor", "pcor", 14, 7))
c.append('  <text class="tcor" x="240" y="78">i</text>')
c.append('  <circle cx="240" cy="40" r="3.5" class="ponta"/>' + num(264, 40, "A"))
c.append('  <circle cx="240" cy="160" r="3.5" class="ponta"/>' + num(264, 160, "B"))
svg("fio-plano", 480, 196, "\n".join(c))

# ---------------------------------------------------------------- 6. espira no plano do papel, corrente anti-horária
c = []
E, Re = (180, 130), 80
c.append(f'  <circle cx="{E[0]}" cy="{E[1]}" r="{Re}" class="cor" style="stroke-width:4"/>')
for ang in (0, 120, 240):  # pontas no sentido anti-horário (na tela: ângulo diminuindo em y para baixo)
    a = math.radians(ang)
    x, y = E[0] + Re * math.cos(a), E[1] - Re * math.sin(a)
    tang = math.atan2(-math.cos(a), -math.sin(a))  # sentido anti-horário na tela
    c.append("  " + ponta_em(x, y, tang, "pcor", 16, 8))
c.append(f'  <text class="tcor" x="{E[0] + Re + 22}" y="{E[1] - 30}">i</text>')
c.append(f'  <circle cx="{E[0]}" cy="{E[1]}" r="3.5" class="ponta"/><text class="rot" x="{E[0] + 14}" y="{E[1] + 4}" style="font-weight:700">C</text>')
svg("espira", 360, 260, "\n".join(c))

# ---------------------------------------------------------------- 7. solenoide
c = []
y0, ry, rx = 120, 52, 13
xs = [150 + 46 * k for k in range(6)]
c.append(f'  <line class="trac" x1="40" y1="{y0}" x2="560" y2="{y0}"/>')
for x in xs:  # metade de trás tracejada (esquerda), da frente cheia (direita) com a corrente descendo
    c.append(f'  <path class="cor" style="stroke-width:2;stroke-dasharray:4 4;opacity:.6" d="M{x} {y0 - ry} A{rx} {ry} 0 0 0 {x} {y0 + ry}"/>')
for i, x in enumerate(xs):
    c.append(f'  <path class="cor" d="M{x} {y0 - ry} A{rx} {ry} 0 0 1 {x} {y0 + ry}"/>')
    c.append("  " + ponta_em(x + rx, y0 + 8, math.pi / 2, "pcor", 12, 6))
    if i < len(xs) - 1:
        c.append(f'  <path class="cor" style="stroke-width:2;stroke-dasharray:4 4;opacity:.6" d="M{x} {y0 + ry} L{xs[i+1]} {y0 - ry}"/>')
c.append(f'  <path class="cor" d="M{xs[0]} {y0 - ry} L{xs[0] - 20} {y0 - ry - 26}"/><path class="cor" d="M{xs[-1]} {y0 + ry} L{xs[-1] + 20} {y0 + ry + 26}"/>')
c.append(f'  <text class="tcor" x="{xs[2] + 34}" y="{y0 - ry - 18}">i</text>')
c.append(f'  <text class="rot" x="{xs[0] - 34}" y="{y0 - 14}" style="font-weight:800;font-size:18px">X</text>')
c.append(f'  <text class="rot" x="{xs[-1] + 40}" y="{y0 - 14}" style="font-weight:800;font-size:18px">Y</text>')
c.append(f'  <circle cx="60" cy="{y0}" r="3.5" class="ponta"/>' + num(60, y0 - 24, "Z"))
svg("solenoide", 600, 230, "\n".join(c))

# ---------------------------------------------------------------- 8. força sobre carga
c = []
def painel(ox, L):
    return letra(ox + 14, 16, L)
W8 = 140
# A: campo entrando, + para a direita
for k, (L, tipo, sinal, v) in enumerate((("A", "entra", 1, (1, 0)), ("B", "entra", -1, (1, 0)), ("C", "dir", 1, (1, 0)), ("D", "sai", 1, (0, -1)))):
    ox = k * W8
    c.append(painel(ox, L))
    livre = [(ox + 30, 116, ox + 120, 156)] if v[0] else [(ox + 30, 70, ox + 90, 156)]
    if tipo == "entra": c.append(grade(ox + 26, 46, ox + W8 - 14, 210, 30, lambda x, y: entra(x, y, 6), livre))
    elif tipo == "sai": c.append(grade(ox + 26, 46, ox + W8 - 14, 210, 30, lambda x, y: sai(x, y, 6), livre))
    else:
        for y in (52, 92, 172, 212): c.append(flecha(ox + 22, y, ox + W8 - 10, y, "campo", "pcampo", 9, 4.5))
    qx, qy = ox + 56, 136
    c.append(carga(qx, qy, sinal))
    c.append(flecha(qx + (14 if v[0] else 0), qy + (-14 if v[1] else 0), qx + 50 * v[0] + (0), qy + 50 * v[1], "vel", "pvel"))
    c.append(f'  <text class="tvel" x="{qx + 34 * v[0] + (16 if v[1] else 0)}" y="{qy + 34 * v[1] - (14 if v[0] else 0)}">v</text>')
    if k: c.append(f'  <line class="trac" x1="{ox + 2}" y1="8" x2="{ox + 2}" y2="226"/>')
svg("forca-carga", 4 * W8, 230, "\n".join(c))

# ---------------------------------------------------------------- 9. força sobre fio
c = []
W9 = 190
# A: campo entrando, fio vertical com corrente para cima
c.append(letra(14, 16, "A"))
c.append(grade(30, 44, 170, 214, 34, lambda x, y: entra(x, y, 6)))
c.append('  <line class="cor" x1="81" y1="216" x2="81" y2="40" style="stroke-width:4"/>' + flecha(81, 150, 81, 100, "cor", "pcor", 14, 7))
c.append('  <text class="tcor" x="92" y="95">i</text>')
# B: entre polos de ímã, fio perpendicular ao papel com corrente saindo
ox = W9
c.append(f'  <line class="trac" x1="{ox}" y1="8" x2="{ox}" y2="226"/>' + letra(ox + 16, 16, "B"))
c.append(f'  <rect class="polN" x="{ox + 14}" y="70" width="40" height="110" rx="4"/><text class="tN" x="{ox + 34}" y="125">N</text>')
c.append(f'  <rect class="polS" x="{ox + 136}" y="70" width="40" height="110" rx="4"/><text class="tS" x="{ox + 156}" y="125">S</text>')
for y in (86, 106, 144, 164): c.append(flecha(ox + 58, y, ox + 132, y, "campo", "pcampo", 9, 4.5))
c.append(f'  <circle cx="{ox + 95}" cy="125" r="13" style="fill:var(--fig-golgi,#F2C47F);stroke:var(--fig-golgi-borda,#A8731F);stroke-width:2.5"/><circle cx="{ox + 95}" cy="125" r="4" class="pcor"/>')
c.append(f'  <text class="tcor" x="{ox + 95}" y="200">i (saindo)</text>')
# C: campo para a direita, fio horizontal com corrente para a direita
ox = 2 * W9
c.append(f'  <line class="trac" x1="{ox}" y1="8" x2="{ox}" y2="226"/>' + letra(ox + 16, 16, "C"))
for y in (56, 96, 166, 206): c.append(flecha(ox + 20, y, ox + W9 - 12, y, "campo", "pcampo", 9, 4.5))
c.append(f'  <line class="cor" x1="{ox + 20}" y1="131" x2="{ox + W9 - 14}" y2="131" style="stroke-width:4"/>' + flecha(ox + 80, 131, ox + 124, 131, "cor", "pcor", 14, 7))
c.append(f'  <text class="tcor" x="{ox + 102}" y="114">i</text>')
svg("forca-fio", 3 * W9, 230, "\n".join(c))

# ---------------------------------------------------------------- 10. fios paralelos
c = []
for k, (L, sent2) in enumerate((("A", -1), ("B", 1))):
    ox = k * 230
    c.append(letra(ox + 16, 16, L))
    for x, s in ((ox + 80, -1), (ox + 160, sent2)):
        c.append(f'  <line class="cor" x1="{x}" y1="40" x2="{x}" y2="200" style="stroke-width:4"/>')
        c.append(flecha(x, 120 - 26 * s, x, 120 + 26 * s, "cor", "pcor", 14, 7))
        c.append(f'  <text class="tcor" x="{x + 16}" y="{120}">i</text>')
    if k: c.append(f'  <line class="trac" x1="{ox}" y1="8" x2="{ox}" y2="212"/>')
svg("fios-paralelos", 460, 216, "\n".join(c))

# ---------------------------------------------------------------- conferência vetorial dos gabaritos
def cruz(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)    # x direita, y para cima, z saindo do papel
neg = lambda v: tuple(-c for c in v)
def mul(s, v): return tuple(s * c for c in v)
checks = {
  "forca A (+, v direita, B entrando) = para cima": (cruz(X, neg(Z)), Y),
  "forca B (-, v direita, B entrando) = para baixo": (mul(-1, cruz(X, neg(Z))), neg(Y)),
  "forca C (v paralela a B) = zero": (cruz(X, X), (0, 0, 0)),
  "forca D (+, v para cima, B saindo) = direita": (cruz(Y, Z), X),
  "fio A (i para cima, B entrando) = esquerda": (cruz(Y, neg(Z)), neg(X)),
  "fio B (i saindo, B para a direita) = para cima": (cruz(Z, X), Y),
  "campo do fio saindo no ponto 1 (acima) = esquerda": (cruz(Z, Y), neg(X)),
  "campo do fio saindo no ponto 2 (direita) = para cima": (cruz(Z, X), Y),
  "campo do fio saindo no ponto 3 (abaixo) = direita": (cruz(Z, neg(Y)), X),
  "campo do fio entrando no ponto 3 (abaixo) = esquerda": (cruz(neg(Z), neg(Y)), neg(X)),
  "fio no plano, i direita, ponto A (acima) = saindo": (cruz(X, Y), Z),
  "fio no plano, i direita, ponto B (abaixo) = entrando": (cruz(X, neg(Y)), neg(Z)),
  # espira anti-horária: no ponto mais baixo a corrente vai para a direita; centro fica acima: dl x r
  "espira anti-horária, centro = saindo": (cruz(X, Y), Z),
}
# solenoide: trecho da frente (z+) com corrente para baixo (-y); centro do eixo fica em -z em relação a ele
checks["solenoide: campo no eixo = para a direita (Y é norte)"] = (cruz(neg(Y), neg(Z)), X)
ok = True
for nome, (obt, esp) in checks.items():
    bom = all((o > 0) == (e > 0) and (o < 0) == (e < 0) for o, e in zip(obt, esp))
    ok &= bom
    print(("ok   " if bom else "ERRO ") + nome)
print("tudo certo" if ok else "HÁ ERROS")
