"""Gera os esquemas de Fenômenos ondulatórios (img/*.svg)."""
import math, pathlib
IMG = pathlib.Path(__file__).resolve().parent.parent / "img"

ESTILO = """<style>
    .fig .lin { stroke: var(--fig-linha, #1C1838); stroke-width: 2.2; fill: none; stroke-linecap: round; stroke-linejoin: round; }
    .fig .fina { stroke: var(--fig-linha, #1C1838); stroke-width: 1.6; fill: none; }
    .fig .grossa { stroke: var(--fig-linha, #1C1838); stroke-width: 6; fill: none; stroke-linecap: round; }
    .fig .onda { stroke: var(--fig-ven-borda, #2C68C9); stroke-width: 3; fill: none; stroke-linecap: round; stroke-linejoin: round; }
    .fig .onda2 { stroke: var(--fig-art-borda, #C23B3B); stroke-width: 3; fill: none; stroke-linecap: round; stroke-linejoin: round; }
    .fig .frente { stroke: var(--fig-ven-borda, #2C68C9); stroke-width: 2; fill: none; }
    .fig .trac { stroke: var(--fig-seta, #6B6788); stroke-width: 1.5; stroke-dasharray: 5 4; fill: none; }
    .fig .grade { stroke: var(--fig-grade, #E2DFEE); stroke-width: 1; }
    .fig .agua { fill: var(--fig-vac, #DCEBFA); }
    .fig .muro { fill: var(--fig-muro, #C9C3DD); stroke: var(--fig-linha, #1C1838); stroke-width: 1.6; }
    .fig .ponta { fill: var(--fig-linha, #1C1838); }
    .fig .rot { fill: var(--fig-linha, #1C1838); font: 500 13px system-ui, sans-serif; text-anchor: middle; }
    .fig .rotp { fill: var(--fig-seta, #6B6788); font: 600 12px system-ui, sans-serif; text-anchor: middle; }
    .fig .letra circle { fill: var(--fig-linha, #1C1838); }
    .fig .letra text { fill: var(--fig-num-fundo, #FFFFFF); font: 700 14px system-ui, sans-serif; text-anchor: middle; dominant-baseline: central; }
    .fig .num circle { fill: var(--fig-num-fundo, #FFFFFF); stroke: var(--fig-linha, #1C1838); stroke-width: 2; }
    .fig .num text { fill: var(--fig-linha, #1C1838); font: 700 14px system-ui, sans-serif; text-anchor: middle; dominant-baseline: central; }
  </style>"""

def svg(nome, w, h, corpo):
    (IMG / f"{nome}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" class="fig fig-{nome}" role="img">\n  {ESTILO}\n{corpo}\n</svg>\n', encoding="utf-8")

def letra(x, y, t): return f'  <g class="letra"><circle cx="{x}" cy="{y}" r="13"/><text x="{x}" y="{y}">{t}</text></g>'
def num(x, y, t): return f'  <g class="num"><circle cx="{x}" cy="{y}" r="12"/><text x="{x}" y="{y}">{t}</text></g>'
def seta(x1, y1, x2, y2, cls="lin"):
    a = math.atan2(y2 - y1, x2 - x1); L = 10; W = 5
    bx, by = x2 - L * math.cos(a), y2 - L * math.sin(a)
    p1 = (bx + W * math.sin(a), by - W * math.cos(a)); p2 = (bx - W * math.sin(a), by + W * math.cos(a))
    return (f'  <line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}"/>'
            f'<path class="ponta" d="M{x2:.1f} {y2:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z"/>')

def pulso(x0, x1, y, cx, larg, alt):
    """Corda reta de x0 a x1 com um pulso (alt>0 crista, alt<0 vale) centrado em cx."""
    pts = []
    for i in range(0, 201):
        x = x0 + (x1 - x0) * i / 200
        u = (x - cx) / (larg / 2)
        dy = alt * (math.cos(u * math.pi / 2) ** 2) if abs(u) < 1 else 0
        pts.append(f"{x:.1f} {y - dy:.1f}")
    return "M" + " L".join(pts)

# 1. Reflexão de pulso: extremidade fixa (A) e livre (B)
c = [letra(18, 20, "A"), letra(300, 20, "B")]
c.append(f'  <path class="lin" d="{pulso(20, 238, 130, 100, 80, 50)}"/>')
c.append(seta(80, 58, 124, 58))
c.append('  <rect class="muro" x="238" y="50" width="18" height="150"/>')
c.append('  <text class="rot" x="247" y="220">parede</text>')
c.append(f'  <path class="lin" d="{pulso(310, 512, 130, 390, 80, 50)}"/>')
c.append(seta(370, 58, 414, 58))
c.append('  <line class="lin" x1="530" y1="40" x2="530" y2="205" style="stroke-width:4"/>')
c.append('  <circle cx="530" cy="130" r="12" style="fill:none;stroke:var(--fig-linha,#1C1838);stroke-width:3.5"/>')
c.append('  <text class="rot" x="500" y="220">anel solto na haste</text>')
c.append('  <line class="trac" x1="282" y1="20" x2="282" y2="225"/>')
svg("pulso-reflexao", 560, 236, "\n".join(c))

# 2. Junção corda fina / corda grossa
c = [f'  <text class="rotp" x="20" y="34" style="text-anchor:start">ANTES</text>', f'  <text class="rotp" x="20" y="162" style="text-anchor:start">DEPOIS</text>']
c.append(f'  <path class="fina" style="stroke-width:2" d="{pulso(30, 280, 100, 140, 90, 50)}"/>')
c.append('  <line class="grossa" x1="280" y1="100" x2="530" y2="100"/>')
c.append(seta(118, 32, 162, 32))
c.append(f'  <path class="fina" style="stroke-width:2" d="{pulso(30, 280, 210, 170, 90, -30)}"/>')
c.append(f'  <path class="grossa" d="{pulso(280, 530, 210, 380, 56, 30)}"/>')
c.append(seta(192, 255, 148, 255)); c.append(seta(360, 160, 404, 160))
c.append(num(170, 255 - 0 if False else 228+28-26, "2") if False else num(222, 248, "2"))
c.append(num(420, 186, "1"))
for y in (100, 210):
    c.append(f'  <circle cx="280" cy="{y}" r="5" class="ponta"/>')
c.append('  <text class="rot" x="155" y="128">corda fina</text><text class="rot" x="405" y="128">corda grossa</text>')
c.append('  <line class="trac" x1="20" y1="142" x2="540" y2="142"/>')
svg("cordas-juncao", 560, 272, "\n".join(c))

# 3. Efeito Doppler: frentes de onda de uma fonte que anda para a direita
c = []
xs, ys, u = 330, 158, 0.5
for t in (25, 50, 75, 100, 125, 150):
    c.append(f'  <circle class="frente" cx="{xs - u * t:.0f}" cy="{ys}" r="{t}"/>')
c.append(f'  <circle cx="{xs}" cy="{ys}" r="11" style="fill:var(--fig-art,#F6CFD3);stroke:var(--fig-art-borda,#C23B3B);stroke-width:2"/>')
c.append(f'  <text class="rot" x="{xs}" y="{ys + 4.5}" style="font-weight:700">F</text>')
c.append(seta(xs - 10, ys - 26, xs + 34, ys - 26))
for x, t in ((520, "A"), (40, "B")):
    c.append(f'  <circle cx="{x}" cy="{ys - 12}" r="9" style="fill:var(--fig-nucleo,#E3DDF6);stroke:var(--fig-linha,#1C1838);stroke-width:2"/>')
    c.append(f'  <path class="lin" d="M{x - 13} {ys + 22} Q{x} {ys - 4} {x + 13} {ys + 22} Z" style="fill:var(--fig-nucleo,#E3DDF6)"/>')
    c.append(letra(x, ys + 46, t))
svg("doppler-frentes", 560, 316, "\n".join(c))

# 4. Refração da luz: raios (A) e peixe na água (B)
c = [letra(18, 20, "A"), letra(318, 20, "B")]
c.append('  <rect class="agua" x="20" y="140" width="270" height="120"/>')
c.append('  <line class="lin" x1="20" y1="140" x2="290" y2="140"/>')
c.append('  <line class="trac" x1="150" y1="34" x2="150" y2="256"/>')
c.append('  <text class="rot" x="268" y="128">ar</text><text class="rot" x="264" y="160">água</text>')
c.append(seta(62, 47, 105, 93.5, "onda2")); c.append('  <line class="onda2" x1="105" y1="93.5" x2="150" y2="140"/>')
c.append(seta(150, 140, 226, 59, "onda2"))
xr = 150 + 112 * math.tan(math.radians(30))
c.append(seta(150, 140, xr, 252, "onda2"))
c.append(num(52, 64, "1")); c.append(num(246, 70, "2")); c.append(num(xr + 20, 238, "3"))
c.append('  <rect class="agua" x="330" y="110" width="220" height="150"/>')
c.append('  <line class="lin" x1="330" y1="110" x2="550" y2="110"/>')
def peixe(x, y, cls):
    return (f'  <path {cls} d="M{x - 26} {y} Q{x - 6} {y - 15} {x + 14} {y} Q{x - 6} {y + 15} {x - 26} {y} Z '
            f'M{x + 14} {y} L{x + 28} {y - 10} L{x + 28} {y + 10} Z"/>')
c.append(peixe(416, 222, 'style="fill:var(--fig-golgi,#F2C47F);stroke:var(--fig-golgi-borda,#A8731F);stroke-width:2"'))
c.append(peixe(416, 172, 'style="fill:none;stroke:var(--fig-golgi-borda,#A8731F);stroke-width:2;stroke-dasharray:4 3"'))
c.append(seta(430, 202, 470, 112, "onda2")); c.append(seta(470, 110, 512, 60, "onda2"))
c.append('  <line class="trac" x1="470" y1="110" x2="424" y2="166"/>')
c.append('  <circle cx="522" cy="46" r="10" style="fill:var(--fig-num-fundo,#fff);stroke:var(--fig-linha,#1C1838);stroke-width:2"/><circle cx="518" cy="50" r="3.5" class="ponta"/>')
c.append(num(366, 222, "4")); c.append(num(366, 172, "5"))
c.append('  <line class="trac" x1="300" y1="16" x2="300" y2="262"/>')
svg("refracao-luz", 560, 270, "\n".join(c))

# 5. Onda sobre papel quadriculado (quadrado = 10 cm)
c = []
for i in range(0, 27): c.append(f'  <line class="grade" x1="{20 + 20 * i}" y1="20" x2="{20 + 20 * i}" y2="220"/>')
for j in range(0, 11): c.append(f'  <line class="grade" x1="20" y1="{20 + 20 * j}" x2="540" y2="{20 + 20 * j}"/>')
c.append('  <line class="fina" x1="20" y1="120" x2="540" y2="120" style="stroke:var(--fig-seta,#6B6788)"/>')
pts = [f"{20 + i:.0f} {120 - 60 * math.sin(2 * math.pi * i / 160):.1f}" for i in range(0, 481, 4)]
c.append(f'  <path class="onda" d="M{" L".join(pts)}"/>')
c.append(seta(520, 120, 556, 120, "fina"))
svg("onda-medidas", 560, 240, "\n".join(c))

# 6. Superposição de pulsos (quadrado = 1 cm)
c = [letra(18, 20, "A"), letra(18, 150, "B")]
for y0, n in ((30, 5), (160, 6)):
    for j in range(0, n): c.append(f'  <line class="grade" x1="40" y1="{y0 + 20 * j}" x2="540" y2="{y0 + 20 * j}"/>')
c.append(f'  <path class="onda" d="{pulso(40, 290, 110, 150, 80, 40)}"/>')
c.append(f'  <path class="onda2" d="{pulso(290, 540, 110, 430, 80, 20)}"/>')
c.append(f'  <line class="lin" x1="40" y1="110" x2="540" y2="110" style="stroke-width:1.2"/>')
c.append(seta(130, 58, 174, 58)); c.append(seta(452, 78, 408, 78))
c.append(f'  <path class="onda" d="{pulso(40, 290, 220, 150, 80, 40)}"/>')
c.append(f'  <path class="onda2" d="{pulso(290, 540, 220, 430, 80, -40)}"/>')
c.append(f'  <line class="lin" x1="40" y1="220" x2="540" y2="220" style="stroke-width:1.2"/>')
c.append(seta(130, 168, 174, 168)); c.append(seta(452, 196, 408, 196))
c.append('  <line class="trac" x1="10" y1="135" x2="550" y2="135"/>')
svg("pulsos-superposicao", 560, 272, "\n".join(c))

# 7. Difração numa abertura larga (A) e estreita (B)
c = [letra(18, 18, "A"), letra(298, 18, "B")]
for ox, ab in ((0, (60, 180)), (280, (110, 130))):
    c.append(f'  <rect class="agua" x="{ox + 20}" y="34" width="250" height="196" rx="8"/>')
    for x in (40, 60, 80, 100): c.append(f'  <line class="frente" x1="{ox + x}" y1="42" x2="{ox + x}" y2="222"/>')
    c.append(f'  <rect class="muro" x="{ox + 112}" y="34" width="10" height="{ab[0] - 34}"/>')
    c.append(f'  <rect class="muro" x="{ox + 112}" y="{ab[1]}" width="10" height="{230 - ab[1]}"/>')
    c.append(seta(ox + 36, 236, ox + 76, 236) if False else "")
c.append('  <defs><clipPath id="clip-dif-a"><rect x="122" y="34" width="148" height="196"/></clipPath><clipPath id="clip-dif-b"><rect x="402" y="34" width="148" height="196"/></clipPath></defs>')
for x in (142, 162, 182, 202, 222, 242):
    r = 34
    c.append(f'  <path class="frente" clip-path="url(#clip-dif-a)" d="M{x - 12} {60 - r * 0.6:.0f} Q{x} 60 {x} 72 L{x} 168 Q{x} 180 {x - 12} {180 + r * 0.6:.0f}"/>')
for r in (20, 40, 60, 80, 100, 120, 140):
    c.append(f'  <path class="frente" clip-path="url(#clip-dif-b)" d="M{402} {120 - r} A{r} {r} 0 0 1 {402} {120 + r}"/>')
svg("difracao-fendas", 560, 244, "\n".join(c))

# 8. Curva de ressonância
c = ['  <path class="lin" d="M60 24 L60 210 L520 210"/>']
for f in range(0, 11, 2):
    x = 60 + 44 * f
    c.append(f'  <line class="lin" x1="{x}" y1="210" x2="{x}" y2="216" style="stroke-width:1.4"/><text class="rotp" x="{x}" y="232">{f}</text>')
c.append('  <text class="rot" x="290" y="258">Frequência da força aplicada (Hz)</text>')
c.append('  <text class="rot" transform="translate(36 117) rotate(-90)">Amplitude da oscilação</text>')
pts = []
for i in range(0, 441, 2):
    f = i / 44
    a = 1 / math.sqrt((16 - f * f) ** 2 + (0.9 * f) ** 2)
    pts.append(f"{60 + i} {200 - 170 * a / (1 / (0.9 * 4)) * 0.98:.1f}")
c.append(f'  <path class="onda2" d="M{" L".join(pts)}"/>')
svg("ressonancia-curva", 540, 270, "\n".join(c))

# 9. Onda estacionária numa corda de 1,2 m
c = []
L0, L1, y = 40, 520, 110
def fuso(sinal):
    pts = [f"{L0 + i:.0f} {y - sinal * 60 * math.sin(3 * math.pi * i / (L1 - L0)):.1f}" for i in range(0, L1 - L0 + 1, 4)]
    return "M" + " L".join(pts)
c.append(f'  <path class="onda" d="{fuso(1)}"/>'); c.append(f'  <path class="onda" d="{fuso(-1)}" style="stroke-dasharray:6 5"/>')
c.append(f'  <line class="fina" x1="{L0}" y1="{y}" x2="{L1}" y2="{y}" style="stroke:var(--fig-seta,#6B6788)"/>')
for x in (L0 - 12, L1):
    c.append(f'  <rect class="muro" x="{x}" y="60" width="12" height="100"/>')
for x, t, dy in ((120, "1", -86), (200, "2", 30), (280, "3", -86), (360, "4", 30), (440, "5", -86)):
    c.append(num(x, y + dy, t))
c.append(f'  <line class="lin" x1="{L0}" y1="190" x2="{L1}" y2="190" style="stroke-width:1.4"/>')
c.append(f'  <line class="lin" x1="{L0}" y1="182" x2="{L0}" y2="198" style="stroke-width:1.4"/><line class="lin" x1="{L1}" y1="182" x2="{L1}" y2="198" style="stroke-width:1.4"/>')
c.append(f'  <text class="rot" x="280" y="212" style="font-weight:700">1,2 m</text>')
svg("onda-estacionaria", 560, 222, "\n".join(c))
print("ok")
