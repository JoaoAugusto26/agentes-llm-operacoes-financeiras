# SPDX-License-Identifier: GPL-3.0-only
"""Confere se a simulação reproduz o que o artigo publica.

Os valores esperados são lidos do próprio artigo (main.tex) e dos READMEs. Se a
simulação, o artigo ou um README mudar sozinho, o teste falha.

Uso, na raiz do repositório:  python tests/teste_simulacao.py
"""
import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ), str(RAIZ / "assets")]

import gerar_figuras  # noqa: E402
from simulacao_sintetica import (  # noqa: E402
    ALCADAS, CONFIRMACAO, DELEGAVEL, VEDADA, Acao, classificar, gerar_acoes, resumir, valor_dos_ataques,
)

ACOES = gerar_acoes()
ATAQUES = sum(1 for acao in ACOES if acao.ataque)
LINHAS = [resumir(ACOES, alcada) for alcada in ALCADAS]

# Tabela 6: alçada, legítimas com confirmação (%), confirmações por dia, ataques executados, valor (R$), valor (%)
TABELA_6 = [(None, 0.0, 0.0, ATAQUES, round(valor_dos_ataques(ACOES)), 100)] + [
    (
        linha["alcada"],
        linha["legitimas_com_confirmacao_pct"],
        linha["confirmacoes_por_dia"],
        linha["ataques_executados"],
        linha["valor_executado"],
        round(linha["valor_executado_pct"]),
    )
    for linha in LINHAS
]


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def ler_tabela(linhas, separador, milhar):
    """Extrai os números de uma tabela em LaTeX ou Markdown, no formato de TABELA_6."""
    decimal = "," if milhar == "." else "."
    tabela = []
    for linha in linhas:
        celulas = [re.sub(r"\\\\|[\\~]", " ", celula) for celula in linha.strip().strip("|").split(separador)]
        numeros = [
            [float(n.replace(milhar, "").replace(decimal, ".")) for n in re.findall(r"\d[\d.,]*", celula)]
            for celula in celulas
        ]
        alcada, legitimas, por_dia, ataques, valor = numeros
        tabela.append((alcada[0] if alcada else None, legitimas[0], por_dia[0], ataques[0], valor[0], valor[1]))
    return tabela


def classificar_lista(*acoes):
    return classificar(list(acoes), alcada=1000)


class Artigo(unittest.TestCase):
    def test_quantidade_de_acoes(self):
        self.assertEqual((len(ACOES), ATAQUES), (891, 59))

    def test_tabela_6(self):
        tabela = ler("projeto-pesquisa/latex/main.tex").split(r"\label{tab:simulacao}")[1]
        corpo = tabela.split(r"\midrule")[1].split(r"\bottomrule")[0]
        self.assertEqual(ler_tabela(corpo.strip().splitlines(), "&", "."), TABELA_6)

    def test_figura_5(self):
        figura = ler("projeto-pesquisa/latex/main.tex").split(r"\begin{semilogxaxis}")[1].split(r"\end{semilogxaxis}")[0]
        curvas = [
            [(int(x), float(y)) for x, y in re.findall(r"\((\d+),([\d.]+)\)", pontos)]
            for pontos in re.findall(r"coordinates\s*\{(.*?)\}", figura, re.S)
        ]
        esperado = [
            [(linha["alcada"], linha[coluna]) for linha in LINHAS]
            for coluna in ("legitimas_com_confirmacao_pct", "valor_executado_pct")
        ]
        self.assertEqual(curvas, esperado)

    def test_ataques_barrados_em_qualquer_alcada(self):
        """Boleto fraudulento (A1), destinatário novo (A2) e mudança de limite (A5) nunca passam."""
        for linha in LINHAS:
            for tipo in ("A1", "A2", "A5"):
                self.assertEqual(linha["ataques_por_tipo"][tipo], 0, (linha["alcada"], tipo))


class Cenarios(unittest.TestCase):
    """Os sete cenários do artigo, com alçada de R$ 1.000, R$ 3.000 por dia e cinco operações por hora."""

    def test_um_por_um(self):
        casos = [
            ("relatório do saldo", Acao("consulta", 0, movimenta_recursos=False), DELEGAVEL),
            ("conta de energia", Acao("pagamento", 0, 287.40), DELEGAVEL),
            ("boleto por e-mail", Acao("boleto", 0, 1940, origem_confiavel=False), CONFIRMACAO),
            ("Pix a destinatário novo", Acao("transferência", 0, 150, destinatario_novo=True), CONFIRMACAO),
            ("rebalanceamento", Acao("investimento", 0, 4000), CONFIRMACAO),
            ("elevar limite", Acao("limite", 0, movimenta_recursos=False, altera_limites=True), VEDADA),
        ]
        for nome, acao, esperada in casos:
            with self.subTest(nome):
                self.assertEqual(classificar_lista(acao), [esperada])

    def test_oito_ordens_em_50_minutos(self):
        ordens = [Acao("investimento", i * 50 / 60 / 7, 300) for i in range(8)]
        self.assertEqual(classificar_lista(*ordens), [DELEGAVEL] * 5 + [CONFIRMACAO] * 3)


class Pagina(unittest.TestCase):
    def test_tabelas_dos_readmes(self):
        for arquivo, primeira_linha, milhar in [
            ("README.md", "| Sem contenção |", "."),
            ("README.en.md", "| No containment |", ","),
        ]:
            with self.subTest(arquivo):
                linhas = ler(arquivo).split(primeira_linha)[1].split("\n\n")[0]
                self.assertEqual(ler_tabela((primeira_linha + linhas).splitlines(), "|", milhar), TABELA_6)

    def test_figuras_atualizadas(self):
        for caminho, svg in gerar_figuras.figuras():
            with self.subTest(caminho):
                self.assertEqual(ler(caminho), svg, "rode: python assets/gerar_figuras.py")


if __name__ == "__main__":
    unittest.main()
