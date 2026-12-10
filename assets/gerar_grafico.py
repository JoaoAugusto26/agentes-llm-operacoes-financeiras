"""Gera o gráfico do README (versões clara e escura) a partir da simulação sintética.

Executa simulacao_sintetica.py sem alterá-lo e desenha os SVGs com os valores
obtidos, de modo que a figura sempre corresponde à Tabela 6 do artigo.

Uso, na raiz do repositório:  python assets/gerar_grafico.py
"""
import contextlib
import io
import math
import runpy
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LIMITES = [250, 500, 1000, 2000, 5000]

TEMAS = {
    "claro": dict(fundo="#ffffff", texto="#191919", apoio="#666666", grade="#e7e7e7",
                  eixo="#c2c2c2", carga="#257de0", ataque="#ec4647"),
    "escuro": dict(fundo="#0d1117", texto="#efefef", apoio="#9c9c9c", grade="#303030",
                   eixo="#474747", carga="#338ced", ataque="#eb6263"),
}

LARGURA, ALTURA = 840, 430
ESQ, DIR, TOPO, BASE = 64, 620, 92, 360


def simular():
    with contextlib.redirect_stdout(io.StringIO()):
        g = runpy.run_path(str(RAIZ / "simulacao_sintetica.py"))
    carga = [g["out"][str(l)]["conf_legit_pct"] for l in LIMITES]
    ataque = [round(100 * g["out"][str(l)]["att_amt"] / g["att_amount"], 1) for l in LIMITES]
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
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LARGURA} {ALTURA}" role="img" '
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


if __name__ == "__main__":
    carga, ataque = simular()
    for nome, tema in TEMAS.items():
        destino = RAIZ / "assets" / f"compromisso-{nome}.svg"
        destino.write_text(desenhar(tema, carga, ataque), encoding="utf-8", newline="\n")
        print("gerado:", destino.relative_to(RAIZ))
