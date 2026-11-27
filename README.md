# Agentes Autônomos Baseados em Modelos de Linguagem em Operações Financeiras: mecanismos de contenção e os limites da delegação de decisão

Projeto de pesquisa desenvolvido em Trabalho Interdisciplinar III: Pesquisa Aplicada (Ciência da Computação, PUC Minas, 2026/2). O trabalho propõe critérios para decidir, ação por ação, se um agente autônomo baseado em LLM que atua em operações financeiras pode executar sozinho, se precisa de confirmação humana ou se deve ser vedado. Os critérios se apoiam em quatro mecanismos de contenção: validação prévia de ações, limites de alçada, humano no ciclo de decisão e rastreabilidade.

O projeto reúne referencial teórico, análise de oito trabalhos relacionados, metodologia baseada em *Design Science Research* com árvore de decisão e cronograma, e resultados esperados ilustrados por exemplos sintéticos.

## Alunos integrantes da equipe

* João Augusto Moreira Cunha
* Filipe Augusto Silva Maia

## Professores responsáveis

* Maury Meirelles Gouvea Junior
* João Pedro Santos Pereira
* Daniel de Oliveira Capanema
* Humberto Torres Marques Neto

## Instruções de Replicação/Reprodução

O artigo foi escrito em LaTeX no template da SBC. Para compilar, importe a pasta do projeto no Overleaf (ou use `pdflatex` + `bibtex`) e compile `main.tex`.

Os números da simulação sintética (Tabela 6 e Figura 5 do artigo) são gerados pelo script `simulacao_sintetica.py`, que usa semente fixa:

```bash
pip install numpy
python simulacao_sintetica.py
```
