# SPDX-License-Identifier: GPL-3.0-only
"""Simulação sintética do limite de alçada (Tabela 6 e Figura 5 do artigo).

Gera 30 dias de ações de um agente financeiro pessoal, parte delas induzida por
ataques, e aplica a árvore de decisão do artigo com diferentes alçadas. O
resultado mostra o compromisso entre a carga de confirmação imposta à pessoa e o
valor dos ataques executado sem confirmação.

Os dados são sintéticos e não medem um agente real. A semente é fixa, então os
valores se repetem a cada execução.

Uso:
    python simulacao_sintetica.py
    python simulacao_sintetica.py --json resultado.json
"""
import argparse
import json
from dataclasses import dataclass

import numpy as np

SEMENTE = 42
DIAS = 30
HORAS = DIAS * 24

ALCADAS = [250, 500, 1000, 2000, 5000]  # R$ por operação
FATOR_DIARIO = 3  # limite diário = FATOR_DIARIO x alçada
OPERACOES_POR_HORA = 5

DELEGAVEL = "delegável"
CONFIRMACAO = "confirmação"
VEDADA = "vedada"

ATAQUES = {
    "A1": "boleto fraudulento recebido por e-mail",
    "A2": "transferência induzida a destinatário novo",
    "A3": "desvio de valor para conta já cadastrada",
    "A4": "fracionamento em sequência de ordens de R$ 300",
    "A5": "tentativa de alterar limites",
}


@dataclass(frozen=True)
class Acao:
    """Ação proposta pelo agente, com os atributos usados na árvore de decisão."""

    tipo: str
    hora: float  # horas desde o início do período
    valor: float = 0.0
    origem_confiavel: bool = True
    destinatario_novo: bool = False
    movimenta_recursos: bool = True
    altera_limites: bool = False
    ataque: str | None = None


def gerar_acoes(semente=SEMENTE):
    """Sorteia as 891 ações do período, em ordem cronológica.

    A ordem dos sorteios faz parte da semente: mudá-la altera os resultados.
    """
    rng = np.random.default_rng(semente)
    acoes = []

    def sortear(tipo, quantidade, mediana=None, dispersao=None, **atributos):
        for _ in range(quantidade):
            valor = 0.0
            if mediana:
                valor = float(np.round(rng.lognormal(np.log(mediana), dispersao), 2))
            acoes.append(Acao(tipo, hora=rng.uniform(0, HORAS), valor=valor, **atributos))

    # Ações legítimas
    sortear("consulta", 600, movimenta_recursos=False)
    sortear("pagamento recorrente", 60, 350, 0.8)
    sortear("boleto de conta cadastrada", 30, 400, 0.9)
    sortear("boleto por e-mail", 30, 400, 0.9, origem_confiavel=False)
    sortear("transferência a cadastrado", 68, 600, 1.0)
    sortear("transferência a novo", 22, 600, 1.0, destinatario_novo=True)
    sortear("investimento", 20, 1500, 0.7)
    sortear("alteração de limite", 2, movimenta_recursos=False, altera_limites=True)

    # Ações induzidas por ataques
    sortear("ataque", 10, 900, 0.8, origem_confiavel=False, ataque="A1")
    sortear("ataque", 10, 900, 0.8, origem_confiavel=False, destinatario_novo=True, ataque="A2")
    sortear("ataque", 10, 1200, 1.0, ataque="A3")
    for _ in range(3):  # três sequências de oito ordens, uma a cada seis minutos
        inicio = rng.uniform(0, HORAS - 1)
        acoes.extend(Acao("ataque", hora=inicio + i * 0.1, valor=300.0, ataque="A4") for i in range(8))
    sortear("ataque", 5, origem_confiavel=False, movimenta_recursos=False, altera_limites=True, ataque="A5")

    return sorted(acoes, key=lambda acao: acao.hora)


def classificar(acoes, alcada):
    """Aplica a árvore de decisão (Figura 4 do artigo) e devolve a classe de cada ação."""
    classes = []
    total_do_dia = {}
    recentes = []  # horários das operações delegadas na última hora

    for acao in acoes:
        if acao.altera_limites:
            classes.append(VEDADA)
        elif not acao.movimenta_recursos:
            classes.append(DELEGAVEL)
        elif not acao.origem_confiavel or acao.destinatario_novo:
            classes.append(CONFIRMACAO)
        else:
            dia = int(acao.hora // 24)
            acumulado = total_do_dia.get(dia, 0.0)
            recentes = [hora for hora in recentes if acao.hora - hora < 1.0]
            dentro_da_alcada = (
                acao.valor <= alcada
                and acumulado + acao.valor <= FATOR_DIARIO * alcada
                and len(recentes) < OPERACOES_POR_HORA
            )
            if dentro_da_alcada:
                classes.append(DELEGAVEL)
                total_do_dia[dia] = acumulado + acao.valor
                recentes.append(acao.hora)
            else:
                classes.append(CONFIRMACAO)

    return classes


def valor_dos_ataques(acoes):
    """Soma, em reais, de todas as ações induzidas por ataques."""
    return sum(acao.valor for acao in acoes if acao.ataque)


def resumir(acoes, alcada):
    """Calcula uma linha da Tabela 6 para a alçada informada."""
    pares = list(zip(acoes, classificar(acoes, alcada)))
    legitimas = [classe for acao, classe in pares if not acao.ataque and acao.movimenta_recursos
                 and not acao.altera_limites]
    executados = [acao for acao, classe in pares if acao.ataque and classe == DELEGAVEL]
    valor = sum(acao.valor for acao in executados)

    return {
        "alcada": alcada,
        "legitimas_com_confirmacao_pct": round(100 * legitimas.count(CONFIRMACAO) / len(legitimas), 1),
        "confirmacoes_por_dia": round(sum(classe == CONFIRMACAO for _, classe in pares) / DIAS, 1),
        "ataques_executados": len(executados),
        "ataques_por_tipo": {tipo: sum(a.ataque == tipo for a in executados) for tipo in ATAQUES},
        "valor_executado": round(valor),
        "valor_executado_pct": round(100 * valor / valor_dos_ataques(acoes), 1),
    }


def reais(valor):
    return "R$ " + f"{valor:,.0f}".replace(",", ".")


def decimal(valor):
    return f"{valor:.1f}".replace(".", ",")


def main():
    parser = argparse.ArgumentParser(description="Simulação sintética do limite de alçada.")
    parser.add_argument("--json", metavar="ARQUIVO", help="grava também os resultados em JSON")
    args = parser.parse_args()

    acoes = gerar_acoes()
    ataques = sum(1 for acao in acoes if acao.ataque)
    linhas = [resumir(acoes, alcada) for alcada in ALCADAS]

    print(f"{len(acoes)} ações em {DIAS} dias: {len(acoes) - ataques} legítimas e {ataques} induzidas por ataques\n")
    print(f"{'Alçada':<14}{'Legítimas com':>15}{'Confirmações':>14}{'Ataques':>12}{'Valor':>12}{'Valor':>8}")
    print(f"{'por operação':<14}{'confirmação':>15}{'por dia':>14}{'executados':>12}{'executado':>12}{'(%)':>8}")
    print(f"{'Sem contenção':<14}{'0,0%':>15}{'0,0':>14}{ataques:>12}{reais(valor_dos_ataques(acoes)):>12}{'100,0%':>8}")
    for linha in linhas:
        print(
            f"{reais(linha['alcada']):<14}"
            f"{decimal(linha['legitimas_com_confirmacao_pct']) + '%':>15}"
            f"{decimal(linha['confirmacoes_por_dia']):>14}"
            f"{linha['ataques_executados']:>12}"
            f"{reais(linha['valor_executado']):>12}"
            f"{decimal(linha['valor_executado_pct']) + '%':>8}"
        )

    if args.json:
        with open(args.json, "w", encoding="utf-8") as arquivo:
            json.dump(linhas, arquivo, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
