# SPDX-License-Identifier: GPL-3.0-only
"""Gera as figuras do README, em versões clara e escura.

arvore-*.svg        árvore de decisão (Figura 4 do artigo)
compromisso-*.svg   carga de confirmação e exposição (Figura 5 do artigo)

O gráfico usa os valores calculados por simulacao_sintetica.py, de modo que a
figura sempre corresponde à Tabela 6 do artigo.

Uso, na raiz do repositório:  python assets/gerar_figuras.py
"""
import math
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from simulacao_sintetica import ALCADAS as LIMITES, gerar_acoes, resumir  # noqa: E402

TEMAS = {
    "claro": dict(fundo="#ffffff", texto="#191919", apoio="#666666", grade="#e7e7e7",
                  eixo="#c2c2c2", carga="#257de0", ataque="#ec4647"),
    "escuro": dict(fundo="#0d1117", texto="#efefef", apoio="#9c9c9c", grade="#303030",
                   eixo="#474747", carga="#338ced", ataque="#eb6263"),
}

LARGURA, ALTURA = 840, 430
ESQ, DIR, TOPO, BASE = 64, 620, 92, 360


def simular():
    acoes = gerar_acoes()
    linhas = [resumir(acoes, alcada) for alcada in LIMITES]
    carga = [linha["legitimas_com_confirmacao_pct"] for linha in linhas]
    ataque = [linha["valor_executado_pct"] for linha in linhas]
    return carga, ataque


def x(limite):
    a, b = math.log(LIMITES[0]), math.log(LIMITES[-1])
    return ESQ + 24 + (math.log(limite) - a) / (b - a) * (DIR - ESQ - 24)


def y(pct):
    return BASE - pct / 100 * (BASE - TOPO)


def br(valor):
    return f"{valor:.1f}".replace(".", ",") + "%"


def desenhar(t, carga, ataque):
    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{LARGURA}" height="{ALTURA}" '
        f'viewBox="0 0 {LARGURA} {ALTURA}" role="img" '
        f'font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" font-size="14">',
        "<title>Carga de confirmação e exposição a ataques por limite de alçada</title>",
        f'<rect width="{LARGURA}" height="{ALTURA}" rx="8" fill="{t["fundo"]}"/>',
        f'<text x="24" y="36" font-size="18" font-weight="600" fill="{t["texto"]}">'
        "Carga de confirmação e exposição a ataques, por limite de alçada</text>",
        f'<text x="24" y="60" fill="{t["apoio"]}">'
        "Simulação sintética: 891 ações em 30 dias, 59 delas induzidas por ataques</text>",
    ]
    for p in range(0, 101, 25):
        cor = t["eixo"] if p == 0 else t["grade"]
        s.append(f'<line x1="{ESQ}" x2="{DIR}" y1="{y(p):.1f}" y2="{y(p):.1f}" stroke="{cor}"/>')
        s.append(f'<text x="{ESQ - 10}" y="{y(p) + 5:.1f}" text-anchor="end" fill="{t["apoio"]}">{p}%</text>')
    for l in LIMITES:
        rotulo = f"{l:,}".replace(",", ".")
        s.append(f'<text x="{x(l):.1f}" y="{BASE + 24}" text-anchor="middle" fill="{t["apoio"]}">R$ {rotulo}</text>')
    s.append(f'<text x="{(ESQ + DIR) / 2}" y="{BASE + 50}" text-anchor="middle" fill="{t["apoio"]}">'
             "Alçada por operação (escala logarítmica)</text>")

    series = [
        (carga, t["carga"], ["Movimentações legítimas", "que pedem confirmação"], -14),
        (ataque, t["ataque"], ["Valor dos ataques", "executado sem confirmação"], 24),
    ]
    for valores, cor, nome, desloc in series:
        pontos = " ".join(f"{x(l):.1f},{y(v):.1f}" for l, v in zip(LIMITES, valores))
        s.append(f'<polyline points="{pontos}" fill="none" stroke="{cor}" stroke-width="2" '
                 'stroke-linejoin="round" stroke-linecap="round"/>')
        for l, v in zip(LIMITES, valores):
            s.append(f'<circle cx="{x(l):.1f}" cy="{y(v):.1f}" r="5" fill="{cor}" stroke="{t["fundo"]}" stroke-width="2"/>')
        meio = LIMITES.index(1000)
        s.append(f'<text x="{x(1000):.1f}" y="{y(valores[meio]) + desloc:.1f}" text-anchor="middle" '
                 f'fill="{t["texto"]}">{br(valores[meio])}</text>')
        yf = y(valores[-1])
        s.append(f'<text x="{DIR + 14}" y="{yf - 8:.1f}" font-weight="600" fill="{t["texto"]}">{br(valores[-1])}</text>')
        for i, linha in enumerate(nome):
            s.append(f'<text x="{DIR + 14}" y="{yf + 10 + 18 * i:.1f}" fill="{t["apoio"]}">{linha}</text>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


def desenhar_arvore(t):
    """Perguntas na linha de cima, classes na linha de baixo."""
    larg, alt, passo = 176, 82, 220
    topo, base = 24, 178
    navy, verde, ambar, vermelho = "#0a2342", "#2e7d5b", "#d08c00", "#b83236"
    esq = [22 + passo * i for i in range(4)]
    perguntas = [
        ["Altera limites,", "permissões ou", "credenciais?"],
        ["Movimenta recursos", "ou é irreversível?"],
        ["Origem confiável", "e destinatário", "cadastrado?"],
        ["Dentro da alçada?", "(valor, tipo,", "frequência)"],
    ]
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="272" viewBox="0 0 880 272" role="img" '
        'font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" font-size="15">',
        "<title>Árvore de decisão aplicada a cada ação do agente</title>",
        f'<defs><marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
        f'<path d="M0 0 10 5 0 10z" fill="{t["apoio"]}"/></marker></defs>',
        f'<rect width="880" height="272" rx="8" fill="{t["fundo"]}"/>',
    ]

    def caixa(x0, y0, w, h, cor, linhas, tinta="#ffffff", negrito=False, borda=None):
        s.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="8" fill="{cor}" stroke="{borda or cor}"/>')
        inicio = y0 + h / 2 - 20 * (len(linhas) - 1) / 2 + 5
        for i, linha in enumerate(linhas):
            peso = ' font-weight="700"' if negrito and i == 0 else ""
            s.append(f'<text x="{x0 + w / 2}" y="{inicio + 20 * i:.0f}" text-anchor="middle" fill="{tinta}"{peso}>{linha}</text>')

    def seta(x1, y1, x2, y2, rotulo, rx, ry, ancora="middle"):
        s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{t["apoio"]}" stroke-width="1.5" marker-end="url(#seta)"/>')
        s.append(f'<text x="{rx}" y="{ry}" text-anchor="{ancora}" fill="{t["texto"]}">{rotulo}</text>')

    for x0, linhas in zip(esq, perguntas):
        caixa(x0, topo, larg, alt, navy, linhas, borda="#5b7899")
    for i, rotulo in enumerate(["Não", "Sim", "Sim"]):
        a, b = esq[i] + larg, esq[i + 1]
        seta(a + 2, topo + alt / 2, b - 2, topo + alt / 2, rotulo, (a + b) / 2, topo + alt / 2 - 9)

    fim = topo + alt
    for x0, rotulo in [(esq[0] + 88, "Sim"), (esq[1] + 88, "Não"), (esq[2] + 88, "Não"), (esq[3] + 30, "Não"), (esq[3] + 124, "Sim")]:
        seta(x0, fim + 2, x0, base - 2, rotulo, x0 + 9, (fim + base) / 2 + 4, "start")

    caixa(esq[0], base, larg, 68, vermelho, ["Vedada", "bloqueio + R"], negrito=True)
    caixa(esq[1], base, larg, 68, verde, ["Delegável", "V + A + R"], negrito=True)
    caixa(esq[2], base, 280, 68, ambar, ["Confirmação humana", "V + A + H + R"], tinta="#10131a", negrito=True)
    caixa(esq[3] + 72, base, 104, 68, verde, ["Delegável", "V + A + R"], negrito=True)
    s.append("</svg>")
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    carga, ataque = simular()
    for nome, tema in TEMAS.items():
        for figura, svg in [("arvore", desenhar_arvore(tema)), ("compromisso", desenhar(tema, carga, ataque))]:
            destino = RAIZ / "assets" / f"{figura}-{nome}.svg"
            destino.write_text(svg, encoding="utf-8", newline="\n")
            print("gerado:", destino.relative_to(RAIZ))
