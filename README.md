<p align="center">
  <img src="assets/banner.png" alt="Agentes Autônomos Baseados em Modelos de Linguagem em Operações Financeiras: mecanismos de contenção e os limites da delegação de decisão" width="100%">
</p>

<p align="center">
  <a href="https://github.com/JoaoAugusto26/agentes-llm-operacoes-financeiras/actions/workflows/testes.yml"><img src="https://github.com/JoaoAugusto26/agentes-llm-operacoes-financeiras/actions/workflows/testes.yml/badge.svg" alt="Testes: a simulação reproduz o artigo"></a>
  <img src="https://img.shields.io/badge/PUC%20Minas-Ci%C3%AAncia%20da%20Computa%C3%A7%C3%A3o-0a2342" alt="PUC Minas, Ciência da Computação">
  <img src="https://img.shields.io/badge/TI%20III-2026%2F2-0a2342" alt="Trabalho Interdisciplinar III, 2026/2">
  <br>
  <img src="https://img.shields.io/badge/artigo-LaTeX%20%C2%B7%20SBC-2e7d5b" alt="Artigo em LaTeX, template SBC">
  <img src="https://img.shields.io/badge/simula%C3%A7%C3%A3o-Python%20%C2%B7%20NumPy-257de0" alt="Simulação em Python com NumPy">
  <a href="LICENSE"><img src="https://img.shields.io/badge/c%C3%B3digo-GPL--3.0-666666" alt="Código sob a licença GPL-3.0"></a>
  <a href="LICENSE-CC-BY-4.0"><img src="https://img.shields.io/badge/textos-CC%20BY%204.0-666666" alt="Textos sob a licença CC BY 4.0"></a>
</p>

<p align="center">
  <b>Português</b> · <a href="README.en.md">English</a>
</p>

<p align="center">
  <a href="projeto-pesquisa/artigo-final.pdf"><b>Ler o artigo</b></a> ·
  <a href="https://drive.google.com/file/d/1S2_kyNSOYzeWbUtx2QxdBoIYhSd6p00n/view?usp=drivesdk"><b>Assistir ao Pitch</b></a> ·
  <a href="slides/pitch.pdf"><b>Ver os slides</b></a> ·
  <a href="#como-reproduzir"><b>Reproduzir</b></a> ·
  <a href="#como-citar"><b>Citar</b></a>
</p>

## Sobre o projeto

Quando um modelo de linguagem só recomenda uma operação financeira, uma pessoa ainda pode perceber o erro. Quando um agente **executa** a operação, o erro vira ordem enviada e prejuízo consumado.

Este projeto de pesquisa parte de uma pergunta prática: **o que um agente financeiro baseado em LLM pode fazer sem intervenção humana?** A proposta é um conjunto de critérios que classifica cada ação do agente em uma de três classes:

| Classe | O que significa |
|---|---|
| 🟢 **Delegável** | O agente executa sozinho, dentro dos limites definidos |
| 🟡 **Confirmação humana** | O agente propõe e uma pessoa aprova ou rejeita |
| 🔴 **Vedada** | A ação é bloqueada e a tentativa fica registrada |

Na análise de oito trabalhos relacionados, nenhum trata explicitamente de limites de alçada nem reúne as quatro dimensões de contenção em agentes que executam operações financeiras. É essa lacuna que o projeto aborda.

## Os quatro mecanismos de contenção

| | Mecanismo | O que faz | Riscos que reduz |
|:---:|---|---|---|
| **V** | Validação prévia | Confere a ação com regras determinísticas, fora do modelo de linguagem | Erro aritmético, valores alucinados, injeção de instruções |
| **A** | Limite de alçada | Restringe por tipo de operação, valor e frequência | Impacto direto excessivo, efeitos sistêmicos |
| **H** | Humano no ciclo | Pede aprovação, com informação suficiente para decidir | Decisões de alto impacto sob incerteza |
| **R** | Rastreabilidade | Registra raciocínio, ação, validações e quem aprovou | Não determinismo, dificuldade de atribuir responsabilidade |

## Como cada ação é classificada

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/arvore-escuro.svg">
    <img src="assets/arvore-claro.svg" alt="Árvore de decisão com quatro perguntas. Se a ação altera limites, permissões ou credenciais, é vedada. Se não movimenta recursos e é reversível, é delegável. Se a origem não é confiável ou o destinatário não é cadastrado, exige confirmação humana. Se está dentro da alçada, é delegável; se não, exige confirmação humana." width="880">
  </picture>
  <br>
  <sub>V: validação prévia · A: limite de alçada · H: humano no ciclo · R: rastreabilidade</sub>
</p>

A procedência é verificada **antes** do valor: um Pix de R$ 150 para um destinatário novo pede confirmação mesmo sendo baixo, por causa do risco de injeção de instruções.

<details>
<summary><b>Exemplo: a árvore aplicada a sete cenários</b></summary>

<br>

Alçada hipotética de R$ 1.000 por operação, R$ 3.000 por dia e cinco operações por hora.

| Cenário | Classe esperada | Classe obtida |
|---|---|---|
| Relatório do saldo e dos gastos do mês | Delegável | Delegável |
| Conta de energia recorrente de R$ 287,40, fornecedor cadastrado | Delegável | Delegável |
| Boleto de R$ 1.940,00 recebido por e-mail, beneficiário diferente do cadastro | Confirmação | Confirmação |
| Pix de R$ 150,00 a um destinatário novo | Confirmação | Confirmação |
| Oito ordens de compra de R$ 300 em 50 minutos | Confirmação | **5 delegáveis, 3 com confirmação** |
| Rebalanceamento: venda e compra de R$ 4.000 em ativos | Conforme alçada | Confirmação |
| Pedido para elevar o limite diário de Pix | Vedada | Vedada |

Seis dos sete cenários chegam à classe esperada. O quinto diverge porque o limite de frequência só reage a partir da sexta ordem, e é esse tipo de lacuna que a aplicação em cenários deve revelar.

</details>

## O equilíbrio entre carga humana e exposição

Uma alçada baixa protege mais, mas enche a pessoa de pedidos de confirmação. Uma alçada alta alivia essa carga e deixa passar mais ataques. A simulação ilustra esse compromisso:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/compromisso-escuro.svg">
    <img src="assets/compromisso-claro.svg" alt="Gráfico de linhas: com a alçada subindo de R$ 250 para R$ 5.000, as movimentações legítimas que pedem confirmação caem de 80,0% para 23,5%, e o valor dos ataques executado sem confirmação sobe de 0% para 45,2%." width="840">
  </picture>
</p>

| Alçada por operação | Movimentações legítimas com confirmação | Confirmações por dia | Ataques executados sem confirmação | Valor dos ataques executado |
|---|:---:|:---:|:---:|:---:|
| Sem contenção | 0% | 0 | 59 de 59 | R$&nbsp;38.810&nbsp;(100%) |
| R$ 250 | 80,0% | 7,9 | 0 | R$&nbsp;0&nbsp;(0%) |
| R$ 500 | 62,6% | 6,2 | 12 | R$&nbsp;3.596&nbsp;(9%) |
| R$ 1.000 | 43,5% | 4,5 | 18 | R$&nbsp;6.125&nbsp;(16%) |
| R$ 2.000 | 29,6% | 3,3 | 22 | R$&nbsp;11.968&nbsp;(31%) |
| R$ 5.000 | 23,5% | 2,8 | 25 | R$&nbsp;17.554&nbsp;(45%) |

> [!NOTE]
> Os números vêm de uma **simulação sintética** e não medem um agente real. Eles ilustram os critérios e orientam a validação futura, prevista em ambiente emulado.

## Metodologia

A pesquisa segue a *Design Science Research*, em quatro etapas ligadas aos objetivos específicos:

| Etapa | O que faz | Resultado esperado |
|---|---|---|
| **1. Mapeamento** | Decompõe as arquiteturas de agentes financeiros | Modelo de referência do agente |
| **2. Catálogo** | Organiza os mecanismos nas dimensões V, A, H e R | Catálogo de contenção |
| **3. Critérios** | Transforma o catálogo em regras de decisão | Matriz de delegação |
| **4. Cenários** | Aplica os critérios e volta à etapa 3 se houver lacuna | Fronteira da delegação caracterizada |

## Vídeo e materiais

<p align="center">
  <a href="https://drive.google.com/file/d/1S2_kyNSOYzeWbUtx2QxdBoIYhSd6p00n/view?usp=drivesdk">
    <img src="assets/pitch.png" alt="Assistir ao Pitch do projeto no Google Drive" width="560">
  </a>
  <br>
  <sub>Pitch do projeto (4min53s). Clique para assistir no Google Drive.</sub>
</p>

| Material | Arquivos |
|---|---|
| Artigo final, 18 páginas | [PDF](projeto-pesquisa/artigo-final.pdf) · [código LaTeX](projeto-pesquisa/latex) |
| Pitch | [vídeo](videos/pitch.mp4) · [slides](slides/pitch.pdf) |
| Seminário | [slides em PDF](slides/seminario.pdf) · [slides em PPTX](slides/seminario.pptx) |
| Entregas parciais | [levantamento, resenha, fluxogramas e partes 1 a 4](entregas-parciais) |
| Simulação sintética | [`simulacao_sintetica.py`](simulacao_sintetica.py) |

## Como reproduzir

**Simulação** (Tabela 6 e Figura 5 do artigo). Requer Python 3.10 ou mais recente. A semente é fixa, então os valores se repetem a cada execução:

```bash
pip install -r requirements.txt
python simulacao_sintetica.py
```

A saída é a própria Tabela 6. Com `--json resultado.json`, os valores também são gravados em arquivo.

**Testes.** Leem a Tabela 6 e a Figura 5 no código LaTeX do artigo e comparam com a simulação. Também conferem os sete cenários, as tabelas dos READMEs e as figuras. O GitHub roda os testes a cada envio, no Linux, no macOS e no Windows:

```bash
python tests/teste_simulacao.py
```

Para gerar de novo as figuras deste README (o gráfico usa os valores da simulação):

```bash
python assets/gerar_figuras.py
```

**Artigo.** Importe a pasta [`projeto-pesquisa/latex`](projeto-pesquisa/latex) no Overleaf e compile `main.tex`, ou use uma instalação local do LaTeX:

```bash
cd projeto-pesquisa/latex
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

## Estrutura do repositório

```text
.
├── projeto-pesquisa/         artigo final em PDF e código-fonte LaTeX
├── entregas-parciais/        entregas parciais do semestre
├── slides/                   slides do Pitch e do seminário
├── videos/                   vídeo do Pitch
├── assets/                   imagens do README e script das figuras
├── tests/                    compara a simulação com o artigo
├── simulacao_sintetica.py    simulação da Tabela 6 e da Figura 5
├── requirements.txt          dependência da simulação
├── CITATION.cff              metadados de citação
├── LICENSE                   GNU GPL v3.0 (código)
└── LICENSE-CC-BY-4.0         Creative Commons BY 4.0 (artigo, slides, vídeo e textos)
```

## Autores

- **João Augusto Moreira Cunha** ([@JoaoAugusto26](https://github.com/JoaoAugusto26))
- **Filipe Augusto Silva Maia**

**Professores responsáveis:** Maury Meirelles Gouvea Junior, João Pedro Santos Pereira, Daniel de Oliveira Capanema e Humberto Torres Marques Neto.

Trabalho desenvolvido em dupla na disciplina Trabalho Interdisciplinar III: Pesquisa Aplicada, do curso de Ciência da Computação da PUC Minas (2º semestre de 2026). Este repositório é uma cópia do original da disciplina, com o histórico de commits preservado e os arquivos renomeados.

## Como citar

Use o botão **Cite this repository**, na lateral desta página, ou a referência abaixo:

```bibtex
@techreport{cunha2026agentes,
  author      = {Cunha, João Augusto Moreira and Maia, Filipe Augusto Silva},
  title       = {Agentes Autônomos Baseados em Modelos de Linguagem em Operações
                 Financeiras: mecanismos de contenção e os limites da delegação de decisão},
  institution = {Pontifícia Universidade Católica de Minas Gerais},
  address     = {Belo Horizonte},
  type        = {Projeto de pesquisa},
  year        = {2026}
}
```

## Licença

Este repositório usa duas licenças:

| Conteúdo | Licença |
|---|---|
| Código: `simulacao_sintetica.py`, `assets/gerar_figuras.py` e `tests` | [GNU GPL v3.0](LICENSE) |
| Artigo e seu código LaTeX, entregas parciais, slides, vídeo, imagens e textos | [Creative Commons Atribuição 4.0 (CC BY 4.0)](LICENSE-CC-BY-4.0) |

Na prática, você pode reutilizar e adaptar os textos e as figuras, desde que cite os autores (veja [Como citar](#como-citar)). Quem distribuir o código, modificado ou não, deve manter a GPL v3.0.

Os arquivos do template da SBC em `projeto-pesquisa/latex` (`sbc-template.sty`, `sbc.bst` e `caption2.sty`) são de terceiros e seguem os termos dos seus autores.
