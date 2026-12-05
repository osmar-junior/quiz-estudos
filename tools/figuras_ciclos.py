"""Gera os esquemas de ciclos de vida (img/ciclo-*.svg). Uso: python3 tools/figuras_ciclos.py"""
import math, pathlib, re

RAIZ = pathlib.Path(__file__).resolve().parent.parent

ESTILO = """<style>
    .fig .caixa { fill: var(--fig-orgao, #F4F2FA); stroke: var(--fig-linha, #1C1838); stroke-width: 1.6; }
    .fig .caixa.hum { fill: var(--fig-hum, #FBEBD5); }
    .fig .caixa.amb { fill: var(--fig-amb, #DDF0E6); }
    .fig .caixa.hosp { fill: var(--fig-hosp, #E6E2FA); }
    .fig .txt { fill: var(--fig-linha, #1C1838); font: 500 13.5px system-ui, sans-serif; text-anchor: middle; }
    .fig .trilha { fill: none; stroke: var(--fig-seta, #6B6788); stroke-width: 2.2; }
    .fig .ponta { fill: var(--fig-seta, #6B6788); }
    .fig .num circle { fill: var(--fig-num-fundo, #FFFFFF); stroke: var(--fig-linha, #1C1838); stroke-width: 2; }
    .fig .num text { fill: var(--fig-linha, #1C1838); font: 700 14px system-ui, sans-serif; text-anchor: middle; dominant-baseline: central; }
    .fig .titulo { fill: var(--fig-linha, #1C1838); font: 700 14px system-ui, sans-serif; text-anchor: middle; }
  </style>"""


def texto(cx, cy, linhas, tam=13.5):
    """Texto centrado em várias linhas; *trecho* vira itálico."""
    alt = 17
    y0 = cy - (len(linhas) - 1) * alt / 2
    out = []
    for i, l in enumerate(linhas):
        partes = re.split(r"(\*[^*]+\*)", l)
        spans = "".join(
            f'<tspan font-style="italic">{p[1:-1]}</tspan>' if p.startswith("*") else p for p in partes if p
        )
        out.append(f'<text class="txt" x="{cx:.1f}" y="{y0 + i * alt:.1f}" dominant-baseline="central">{spans}</text>')
    return "\n  ".join(out)


def caixa(cx, cy, w, h, linhas, n, tipo=""):
    x, y = cx - w / 2, cy - h / 2
    return (f'<rect class="caixa {tipo}" x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="14"/>\n  '
            + texto(cx, cy, linhas) +
            f'\n  <g class="num"><circle cx="{x + 4:.1f}" cy="{y + 4:.1f}" r="13"/><text x="{x + 4:.1f}" y="{y + 4:.1f}">{n}</text></g>')


def ponta(x, y, ang):
    """Triângulo de seta apontando no ângulo ang (radianos)."""
    a, b = 9, 6
    p1 = (x + a * math.cos(ang), y + a * math.sin(ang))
    p2 = (x - b * math.cos(ang) + b * math.sin(ang), y - b * math.sin(ang) - b * math.cos(ang))
    p3 = (x - b * math.cos(ang) - b * math.sin(ang), y - b * math.sin(ang) + b * math.cos(ang))
    return f'<path class="ponta" d="M{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} L{p3[0]:.1f} {p3[1]:.1f} Z"/>'


def ciclo_anel(nome, etapas, W=600, H=480, cx=300, cy=240, rx=218, ry=186, w=176, h=62):
    n = len(etapas)
    angs = [-math.pi / 2 + 2 * math.pi * i / n for i in range(n)]
    pts = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in angs]
    corpo = [f'<ellipse class="trilha" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>']
    # pontas de seta no meio de cada trecho, no sentido horário
    for i in range(n):
        a = angs[i] + math.pi / n
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        tang = math.atan2(ry * math.cos(a), -rx * math.sin(a))
        corpo.append(ponta(x, y, tang))
    for i, (p, (linhas, tipo)) in enumerate(zip(pts, etapas)):
        corpo.append(caixa(p[0], p[1], w, h, linhas, i + 1, tipo))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" class="fig fig-{nome}" role="img">\n  {ESTILO}\n  '
           + "\n  ".join(corpo) + "\n</svg>\n")
    (RAIZ / "img" / f"{nome}.svg").write_text(svg, encoding="utf-8")


def seta(x1, y1, x2, y2):
    ang = math.atan2(y2 - y1, x2 - x1)
    xe, ye = x2 - 8 * math.cos(ang), y2 - 8 * math.sin(ang)
    return f'<line class="trilha" x1="{x1}" y1="{y1}" x2="{xe:.1f}" y2="{ye:.1f}"/>' + ponta(xe, ye, ang)


def ciclo_tenia():
    W, H = 480, 500
    c = []
    # caixas: (cx, cy, linhas, número, tipo)
    B = {
        1: (240, 52, ["Tênia adulta no intestino", "humano (teníase)"], "hum"),
        2: (240, 148, ["Ovos eliminados", "nas fezes humanas"], "amb"),
        3: (118, 256, ["Porco ingere", "os ovos"], "hosp"),
        4: (118, 352, ["Cisticercos na", "carne do porco"], "hosp"),
        5: (118, 448, ["Pessoa come a carne", "crua ou malcozida"], "hum"),
        6: (362, 256, ["Pessoa ingere ovos", "em água ou alimentos"], "hum"),
        7: (362, 352, ["Cisticercos em músculos", "e cérebro (cisticercose)"], "hum"),
    }
    w, h = 186, 62
    c.append(seta(240, 52 + h / 2, 240, 148 - h / 2))
    c.append(seta(214, 148 + h / 2, 140, 256 - h / 2))
    c.append(seta(266, 148 + h / 2, 340, 256 - h / 2))
    c.append(seta(118, 256 + h / 2, 118, 352 - h / 2))
    c.append(seta(118, 352 + h / 2, 118, 448 - h / 2))
    c.append(seta(362, 256 + h / 2, 362, 352 - h / 2))
    # retorno 5 → 1 pela esquerda
    c.append(f'<path class="trilha" d="M{118 - w / 2} 448 L14 448 L14 52 L{240 - w / 2 - 8} 52"/>')
    c.append(ponta(240 - w / 2 - 8, 52, 0))
    for n, (x, y, linhas, tipo) in B.items():
        c.append(caixa(x, y, w, h, linhas, n, tipo))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" class="fig fig-ciclo-tenia" role="img">\n  {ESTILO}\n  '
           + "\n  ".join(c) + "\n</svg>\n")
    (RAIZ / "img" / "ciclo-tenia.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    ciclo_anel("ciclo-ascaris", [
        (["Ovos eliminados", "nas fezes"], "amb"),
        (["Ovos no solo, na água", "e nos alimentos"], "amb"),
        (["Pessoa ingere os ovos;", "larvas saem no intestino"], "hum"),
        (["Pelo sangue, larvas vão ao", "fígado, coração e pulmões"], "hum"),
        (["Larvas sobem pela", "traqueia e são engolidas"], "hum"),
        (["Vermes adultos no", "intestino delgado"], "hum"),
    ])
    ciclo_anel("ciclo-schistosoma", [
        (["Vermes adultos nas", "veias do sistema porta"], "hum"),
        (["Ovos eliminados", "nas fezes"], "amb"),
        (["Ovos na água doce", "liberam larvas"], "amb"),
        (["Larvas penetram no", "caramujo *Biomphalaria*"], "hosp"),
        (["Caramujo libera", "cercárias na água"], "hosp"),
        (["Cercárias penetram", "na pele humana"], "hum"),
    ])
    ciclo_tenia()
    print("ok")
