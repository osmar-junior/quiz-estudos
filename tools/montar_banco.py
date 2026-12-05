"""Converte as fontes de questões (data/fontes/*.txt) em data/banco.json e valida o banco.

Formato de cada questão:

    ## <id> | <dificuldade 1-3> | <tema>
    Q: enunciado (pode continuar nas linhas seguintes)
    * alternativa correta
      > explicação
    - alternativa errada
      > explicação

Marcação aceita no texto: **negrito**, *itálico*, ~subscrito~, ^sobrescrito^.
Uso: python3 tools/montar_banco.py
"""
import json, re, sys, pathlib
from collections import Counter

RAIZ = pathlib.Path(__file__).resolve().parent.parent
MATERIAS = [{"id": "bio", "nome": "Biologia"}, {"id": "fis", "nome": "Física"}]
ASSUNTOS = [
    {"id": "vermes", "materia": "bio", "nome": "Doenças causadas por vermes", "arquivo": "vermes.txt"},
    {"id": "resp", "materia": "bio", "nome": "Sistema respiratório", "arquivo": "resp.txt"},
    {"id": "cardio", "materia": "bio", "nome": "Sistema cardiovascular", "arquivo": "cardio.txt"},
    {"id": "org", "materia": "bio", "nome": "Organelas citoplasmáticas", "arquivo": "org.txt"},
    {"id": "prot", "materia": "bio", "nome": "Proteínas e enzimas", "arquivo": "prot.txt"},
    {"id": "ondas", "materia": "fis", "nome": "Fenômenos ondulatórios", "arquivo": "ondas.txt"},
    {"id": "mag", "materia": "fis", "nome": "Magnetismo", "arquivo": "mag.txt"},
]
# Figuras (img/<nome>.svg) com o texto alternativo lido por leitores de tela.
FIGURAS = {
    "coracao": "Esquema do coração em vista frontal, com cavidades, valvas e grandes vasos numerados de 1 a 12. Azul indica sangue pobre em oxigênio e vermelho, sangue rico em oxigênio.",
    "vias-aereas": "Esquema do sistema respiratório em vista frontal, com vias aéreas, pulmões, alvéolos e diafragma numerados de 1 a 10. O pulmão à esquerda de quem olha tem três lobos e o outro tem dois lobos e uma reentrância para o coração.",
    "alveolo": "Esquema de um alvéolo pulmonar ligado a um bronquíolo e envolvido por um capilar. O capilar vai do azul (ponto 3) ao vermelho (ponto 4). A seta A vai do alvéolo para o sangue e a seta B, do sangue para o alvéolo.",
    "ventilacao": "Dois painéis do tórax. No A, a caixa torácica está ampliada, o diafragma está mais baixo e achatado, e uma seta mostra o ar entrando. No B, a caixa torácica está menor, o diafragma está em cúpula, mais alto, e uma seta mostra o ar saindo.",
    "ciclo-ascaris": "Ciclo do Ascaris lumbricoides em seis etapas: 1 ovos nas fezes, 2 ovos no solo, na água e nos alimentos, 3 pessoa ingere os ovos e as larvas saem no intestino, 4 larvas vão pelo sangue ao fígado, coração e pulmões, 5 larvas sobem pela traqueia e são engolidas, 6 vermes adultos no intestino delgado.",
    "ciclo-schistosoma": "Ciclo do Schistosoma mansoni em seis etapas: 1 vermes adultos nas veias do sistema porta, 2 ovos nas fezes, 3 ovos na água doce liberam larvas, 4 larvas penetram no caramujo Biomphalaria, 5 caramujo libera cercárias na água, 6 cercárias penetram na pele humana.",
    "ciclo-tenia": "Ciclo da Taenia solium: 1 tênia adulta no intestino humano (teníase), 2 ovos nas fezes; de um lado, 3 porco ingere os ovos, 4 cisticercos na carne do porco, 5 pessoa come a carne crua ou malcozida, voltando a 1; do outro, 6 pessoa ingere ovos em água ou alimentos, 7 cisticercos em músculos e cérebro (cisticercose).",
    "celula-animal": "Esquema de célula animal com estruturas numeradas: 1 núcleo, 2 retículo com ribossomos, 3 retículo em tubos sem ribossomos, 4 pilha de sacos achatados com vesículas, 5 organela alongada com dobras internas, 6 bolsa com grânulos, 7 bolsa com cristal central, 8 par de cilindros perpendiculares, 9 grânulos em fila, 10 membrana externa.",
    "celula-vegetal": "Esquema de célula vegetal com estruturas numeradas: 1 camada externa espessa, 2 grande bolsa central, 3 organelas verdes com pilhas internas, 4 organela alongada com dobras, 5 núcleo junto à borda, 6 membrana logo abaixo da camada externa.",
    "mito-cloro": "Duas organelas. A: duas membranas, com a interna formando dobras (2) e o espaço interno (3), além de um anel de DNA. B: duas membranas (4), pilhas de bolsas achatadas (5), fluido interno (6) e um anel de DNA.",
    "circulacao": "Esquema da circulação dupla: coração com quatro cavidades numeradas de 1 a 4, pulmões, tecidos do corpo e quatro vasos numerados de 5 a 8, com setas indicando o sentido do sangue.",
    "aminoacido": "Dois painéis. A: um aminoácido com o carbono central (2) ligado a H2N (1), COOH (3), um H (4) e um R (5). B: dois aminoácidos unidos; a ligação entre o C de um e o N do outro está destacada (6) e uma molécula de H2O (7) aparece liberada.",
    "graficos-enzima": "Três gráficos de velocidade de reação. A: velocidade por temperatura, subindo até um pico perto de 37 °C e caindo bruscamente até zero perto de 50 °C. B: velocidade por pH, com a curva X com pico em pH 2 e a curva Y com pico em pH 8. C: velocidade por concentração de substrato, subindo rápido no início e depois ficando quase plana, perto de uma linha tracejada de máximo.",
    "energia-ativacao": "Gráfico de energia ao longo de uma reação. Duas curvas partem do mesmo nível de reagentes e terminam no mesmo nível de produtos, mais baixo. A curva 1 tem um pico alto e a curva 2, um pico mais baixo. A seta a vai dos reagentes ao topo da curva 1, a seta b vai dos reagentes ao topo da curva 2 e a seta c mostra a diferença entre reagentes e produtos.",
    "inibicao": "Três painéis com uma enzima E e um substrato S. A: o substrato encaixado no sítio ativo. B: uma molécula I, parecida com o substrato, ocupa o sítio ativo, e o substrato fica de fora. C: a molécula I está presa na lateral da enzima, o sítio ativo está deformado e o substrato fica de fora.",
    "pulso-reflexao": "Dois painéis com um pulso em forma de crista andando para a direita numa corda. A: a corda termina presa a uma parede. B: a corda termina num anel solto que desliza numa haste vertical.",
    "cordas-juncao": "Uma corda fina ligada a uma corda grossa. Antes: uma crista anda na corda fina em direção à junção. Depois: na corda grossa segue para a direita uma crista menor e mais estreita (1); na corda fina volta para a esquerda um vale (2).",
    "doppler-frentes": "Frentes de onda circulares emitidas por uma fonte F que anda para a direita. À direita da fonte as frentes estão mais juntas e à esquerda, mais espaçadas. O observador A está à direita e o B, à esquerda.",
    "refracao-luz": "Dois painéis. A: um raio de luz (1) chega do ar à superfície da água; o raio 2 volta para o ar com o mesmo ângulo e o raio 3 entra na água, mais próximo da normal tracejada. B: um peixe na água na posição 4 e uma imagem tracejada do peixe mais acima, na posição 5; a luz sai do peixe, desvia na superfície e chega ao olho do observador.",
    "onda-medidas": "Uma onda desenhada em papel quadriculado. Da linha do meio até a crista há 3 quadrados, e entre duas cristas seguidas há 8 quadrados. O trecho desenhado tem três ondas completas.",
    "pulsos-superposicao": "Dois painéis em papel quadriculado, cada um com dois pulsos que andam um em direção ao outro. A: à esquerda, uma crista de 2 quadrados indo para a direita; à direita, uma crista de 1 quadrado indo para a esquerda. B: à esquerda, uma crista de 2 quadrados indo para a direita; à direita, um vale de 2 quadrados indo para a esquerda.",
    "difracao-fendas": "Vista de cima de ondas na água chegando pela esquerda, em frentes retas, a uma barreira. A: a abertura na barreira é larga e as frentes seguem quase retas, só curvando nas bordas. B: a abertura é estreita, do tamanho da distância entre as frentes, e depois dela as frentes ficam semicirculares.",
    "ressonancia-curva": "Gráfico da amplitude de oscilação de uma estrutura em função da frequência da força aplicada, de 0 a 10 Hz. A amplitude é baixa no começo, tem um pico estreito em 4 Hz e depois cai, ficando bem baixa em 8 e 10 Hz.",
    "onda-estacionaria": "Uma corda de 1,2 m presa nas duas pontas vibrando em três fusos. Os pontos 1, 3 e 5 ficam no meio dos fusos, onde a corda mais se afasta da posição de equilíbrio; os pontos 2 e 4 ficam onde as linhas se cruzam.",
    "ima-linhas": "Um ímã em barra, com o polo norte à esquerda e o sul à direita, e suas linhas de campo com setas. O ponto 1 fica à esquerda do polo norte, no eixo; o 2, logo acima do meio do ímã; o 3, mais acima, mais longe; o 4, à direita do polo sul, no eixo. Perto do ímã as linhas são mais juntas.",
    "ima-partido": "Um ímã em barra com o norte à esquerda e o sul à direita é cortado ao meio. O pedaço da esquerda tem o norte na ponta e a face do corte marcada X; o da direita tem a face do corte marcada Y e o sul na ponta.",
    "terra-campo": "A Terra com o eixo geográfico vertical (norte em cima) e um eixo magnético um pouco inclinado, formando o ângulo α com ele. O polo magnético próximo ao norte geográfico é P e o próximo ao sul é Q. As linhas de campo saem perto de Q e entram perto de P, e uma bússola ao lado tem o polo norte da agulha apontando para cima.",
    "fio-pontos": "Vista de frente de um fio perpendicular ao papel, com a corrente saindo do papel. Em volta, à mesma distância d, ficam o ponto 1 (acima), o 2 (à direita), o 3 (abaixo) e o 4 (à esquerda). O ponto 5 fica à direita, a uma distância 2d.",
    "fio-plano": "Um fio reto horizontal no plano do papel, com corrente para a direita. O ponto A fica acima do fio e o ponto B, abaixo.",
    "espira": "Uma espira circular no plano do papel, com corrente no sentido anti-horário e o centro marcado C.",
    "solenoide": "Um solenoide horizontal com seis espiras. Nos trechos da frente, desenhados em linha cheia, a corrente desce. A extremidade esquerda é X e a direita é Y; o ponto Z fica à esquerda de X, no eixo.",
    "forca-carga": "Quatro painéis com uma carga e sua velocidade v. A: campo entrando no papel, carga positiva indo para a direita. B: campo entrando no papel, carga negativa indo para a direita. C: linhas de campo para a direita, carga positiva indo para a direita. D: campo saindo do papel, carga positiva subindo.",
    "forca-fio": "Três painéis com um fio e sua corrente i. A: campo entrando no papel, fio vertical com corrente para cima. B: fio perpendicular ao papel, com corrente saindo, entre o polo norte de um ímã (à esquerda) e o polo sul (à direita). C: linhas de campo para a direita e fio horizontal com corrente também para a direita.",
    "fios-paralelos": "Dois painéis com dois fios verticais paralelos. A: as duas correntes sobem. B: a corrente do fio da esquerda sobe e a do fio da direita desce.",
}


def ler(assunto):
    caminho = RAIZ / "data" / "fontes" / assunto["arquivo"]
    if not caminho.exists():
        return []
    questoes, atual, alvo = [], None, None
    for n, linha in enumerate(caminho.read_text(encoding="utf-8").splitlines(), 1):
        s = linha.rstrip()
        if not s.strip() or s.lstrip().startswith("#!"):
            continue
        if s.startswith("## "):
            partes = [p.strip() for p in s[3:].split("|")]
            atual = {"id": partes[0], "assunto": assunto["id"], "dificuldade": int(partes[1]),
                     "tema": partes[2] if len(partes) > 2 else "", "enunciado": "", "alternativas": [], "correta": None,
                     "_linha": n}
            questoes.append(atual)
            alvo = "enunciado"
        elif s.startswith("IMG:"):
            atual["imagem"] = s[4:].strip()
        elif s.startswith("Q:"):
            atual["enunciado"] = s[2:].strip()
            alvo = "enunciado"
        elif s.startswith("* ") or s.startswith("- "):
            if s.startswith("* "):
                atual["correta"] = len(atual["alternativas"])
            atual["alternativas"].append({"texto": s[2:].strip(), "explicacao": ""})
            alvo = "texto"
        elif s.lstrip().startswith("> "):
            atual["alternativas"][-1]["explicacao"] = (atual["alternativas"][-1]["explicacao"] + " " + s.lstrip()[2:].strip()).strip()
            alvo = "explicacao"
        else:  # continuação
            if alvo == "enunciado":
                atual["enunciado"] += "\n" + s.strip()
            elif alvo == "texto":
                atual["alternativas"][-1]["texto"] += " " + s.strip()
            else:
                atual["alternativas"][-1]["explicacao"] += " " + s.strip()
    return questoes


def validar(questoes):
    erros = []
    ids = Counter(q["id"] for q in questoes)
    for i, c in ids.items():
        if c > 1:
            erros.append(f"id repetido: {i}")
    for q in questoes:
        onde = f'{q["id"]} (linha {q["_linha"]})'
        if not q["enunciado"]:
            erros.append(f"{onde}: sem enunciado")
        if len(q["alternativas"]) != 5:
            erros.append(f'{onde}: {len(q["alternativas"])} alternativas')
        if q["correta"] is None:
            erros.append(f"{onde}: sem alternativa correta")
        if sum(1 for a in q["alternativas"] if a["texto"]) != len(q["alternativas"]):
            erros.append(f"{onde}: alternativa vazia")
        for k, a in enumerate(q["alternativas"]):
            if not a["explicacao"]:
                erros.append(f"{onde}: alternativa {k+1} sem explicação")
            for campo in ("texto", "explicacao"):
                if a[campo].count("*") % 2 or a[campo].count("~") % 2:
                    erros.append(f"{onde}: marcação desbalanceada em {campo} {k+1}")
        if q["enunciado"].count("*") % 2:
            erros.append(f"{onde}: marcação desbalanceada no enunciado")
        if q["dificuldade"] not in (1, 2, 3):
            erros.append(f"{onde}: dificuldade inválida")
        if q.get("imagem") and (q["imagem"] not in FIGURAS or not (RAIZ / "img" / f'{q["imagem"]}.svg').exists()):
            erros.append(f'{onde}: figura inexistente {q["imagem"]}')
        textos = [a["texto"].lower() for a in q["alternativas"]]
        if len(set(textos)) != len(textos):
            erros.append(f"{onde}: alternativas repetidas")
    return erros


def main():
    todas, resumo = [], []
    for a in ASSUNTOS:
        qs = ler(a)
        todas += qs
        dif = Counter(q["dificuldade"] for q in qs)
        pos = Counter(q["correta"] for q in qs)
        resumo.append(f'{a["id"]}: {len(qs)} questões | básicas {dif[1]}, intermediárias {dif[2]}, avançadas {dif[3]} | posição da correta {dict(sorted(pos.items()))}')
    erros = validar(todas)
    for r in resumo:
        print(r)
    if erros:
        print("\nERROS:")
        for e in erros:
            print(" -", e)
        sys.exit(1)
    for q in todas:
        q.pop("_linha", None)
    banco = {"versao": 2, "materias": MATERIAS,
             "assuntos": [{"id": a["id"], "materia": a["materia"], "nome": a["nome"]} for a in ASSUNTOS],
             "figuras": FIGURAS,
             "questoes": todas}
    (RAIZ / "data" / "banco.json").write_text(json.dumps(banco, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"\nbanco.json gravado com {len(todas)} questões.")


if __name__ == "__main__":
    main()
