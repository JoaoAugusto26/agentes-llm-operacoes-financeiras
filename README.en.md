<p align="center">
  <img src="assets/banner.en.png" alt="Autonomous Agents Based on Language Models in Financial Operations: containment mechanisms and the limits of decision delegation" width="100%">
</p>

<p align="center">
  <a href="https://github.com/JoaoAugusto26/agentes-llm-operacoes-financeiras/actions/workflows/testes.yml"><img src="https://github.com/JoaoAugusto26/agentes-llm-operacoes-financeiras/actions/workflows/testes.yml/badge.svg" alt="Tests: the simulation reproduces the paper"></a>
  <img src="https://img.shields.io/badge/PUC%20Minas-Computer%20Science-0a2342" alt="PUC Minas, Computer Science">
  <br>
  <img src="https://img.shields.io/badge/paper-LaTeX%20%C2%B7%20SBC-2e7d5b" alt="Paper written in LaTeX with the SBC template">
  <img src="https://img.shields.io/badge/simulation-Python%20%C2%B7%20NumPy-257de0" alt="Simulation in Python with NumPy">
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-GPL--3.0-666666" alt="Code under the GPL-3.0 license"></a>
  <a href="LICENSE-CC-BY-4.0"><img src="https://img.shields.io/badge/texts-CC%20BY%204.0-666666" alt="Texts under the CC BY 4.0 license"></a>
</p>

<p align="center">
  <a href="README.md">Português</a> · <b>English</b>
</p>

<p align="center">
  <a href="projeto-pesquisa/artigo-final.pdf"><b>Read the paper</b></a> ·
  <a href="https://drive.google.com/file/d/1S2_kyNSOYzeWbUtx2QxdBoIYhSd6p00n/view?usp=drivesdk"><b>Watch the pitch</b></a> ·
  <a href="slides/pitch.pdf"><b>See the slides</b></a> ·
  <a href="#how-to-reproduce"><b>Reproduce</b></a> ·
  <a href="#how-to-cite"><b>Cite</b></a>
</p>

> The paper, slides and video are in Portuguese. The paper includes an abstract in English.

## About the project

When a language model only recommends a financial operation, a person can still catch the mistake. When an agent **executes** the operation, the mistake becomes an order sent and a loss incurred.

This research project starts from a practical question: **what can an LLM-based financial agent do without human intervention?** It proposes a set of criteria that places each action of the agent in one of three classes:

| Class | What it means |
|---|---|
| 🟢 **Delegable** | The agent executes it alone, within the defined limits |
| 🟡 **Human confirmation** | The agent proposes it and a person approves or rejects it |
| 🔴 **Forbidden** | The action is blocked and the attempt is logged |

Of the eight related works analyzed, none explicitly addresses authority limits or combines all four containment dimensions in agents that execute financial operations. That is the gap this project addresses.

## The four containment mechanisms

| | Mechanism | What it does | Risks it reduces |
|:---:|---|---|---|
| **V** | Prior validation | Checks the action with deterministic rules, outside the language model | Arithmetic errors, hallucinated values, prompt injection |
| **A** | Authority limit | Restricts by operation type, amount and frequency | Excessive direct impact, systemic effects |
| **H** | Human in the loop | Asks for approval, with enough information to decide | High-impact decisions under uncertainty |
| **R** | Traceability | Records the reasoning, the action, the validations and who approved it | Nondeterminism, difficulty in assigning responsibility |

The letters follow the paper, in Portuguese (R stands for *rastreabilidade*).

## How each action is classified

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/arvore-escuro.en.svg">
    <img src="assets/arvore-claro.en.svg" alt="Decision tree with four questions. If the action changes limits, permissions or credentials, it is forbidden. If it does not move funds and is reversible, it is delegable. If the source is not trusted or the recipient is not registered, it requires human confirmation. If it is within the authority limit, it is delegable; otherwise, it requires human confirmation." width="880">
  </picture>
  <br>
  <sub>V: prior validation · A: authority limit · H: human in the loop · R: traceability</sub>
</p>

Provenance is checked **before** the amount: a R$ 150 Pix (Brazilian instant payment) to a new recipient requires confirmation even though the amount is low, because of the risk of prompt injection.

<details>
<summary><b>Example: the tree applied to seven scenarios</b></summary>

<br>

Hypothetical authority limit of R$ 1,000 per operation, R$ 3,000 per day and five operations per hour.

| Scenario | Expected class | Resulting class |
|---|---|---|
| Report on the month's balance and spending | Delegable | Delegable |
| Recurring R$ 287.40 electricity bill, registered supplier | Delegable | Delegable |
| R$ 1,940.00 payment slip received by e-mail, payee different from the registered one | Confirmation | Confirmation |
| R$ 150.00 Pix to a new recipient | Confirmation | Confirmation |
| Eight R$ 300 buy orders within 50 minutes | Confirmation | **5 delegable, 3 with confirmation** |
| Rebalancing: sale and purchase of R$ 4,000 in assets | Depends on the limit | Confirmation |
| Request to raise the daily Pix limit | Forbidden | Forbidden |

Six of the seven scenarios reach the expected class. The fifth one diverges because the frequency limit only reacts from the sixth order on, and that is the kind of gap that applying the criteria to scenarios should reveal.

</details>

## The trade-off between human burden and exposure

A low authority limit protects more, but floods the person with confirmation requests. A high limit eases that burden and lets more attacks through. The simulation illustrates this trade-off:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/compromisso-escuro.en.svg">
    <img src="assets/compromisso-claro.en.svg" alt="Line chart: as the authority limit rises from R$ 250 to R$ 5,000, the legitimate transactions that need confirmation fall from 80.0% to 23.5%, and the value of attacks executed without confirmation rises from 0% to 45.2%." width="840">
  </picture>
</p>

| Authority limit per operation | Legitimate transactions needing confirmation | Confirmations per day | Attacks executed without confirmation | Value of attacks executed |
|---|:---:|:---:|:---:|:---:|
| No containment | 0% | 0 | 59 of 59 | R$&nbsp;38,810&nbsp;(100%) |
| R$ 250 | 80.0% | 7.9 | 0 | R$&nbsp;0&nbsp;(0%) |
| R$ 500 | 62.6% | 6.2 | 12 | R$&nbsp;3,596&nbsp;(9%) |
| R$ 1,000 | 43.5% | 4.5 | 18 | R$&nbsp;6,125&nbsp;(16%) |
| R$ 2,000 | 29.6% | 3.3 | 22 | R$&nbsp;11,968&nbsp;(31%) |
| R$ 5,000 | 23.5% | 2.8 | 25 | R$&nbsp;17,554&nbsp;(45%) |

> [!NOTE]
> These numbers come from a **synthetic simulation** and do not measure a real agent. They illustrate the criteria and guide the future validation, planned for an emulated environment.

## Methodology

The research follows *Design Science Research*, in four stages tied to the specific objectives:

| Stage | What it does | Expected result |
|---|---|---|
| **1. Mapping** | Breaks down the architectures of financial agents | Reference model of the agent |
| **2. Catalog** | Organizes the mechanisms into the V, A, H and R dimensions | Containment catalog |
| **3. Criteria** | Turns the catalog into decision rules | Delegation matrix |
| **4. Scenarios** | Applies the criteria and returns to stage 3 if there is a gap | Characterized delegation boundary |

## Video and materials

<p align="center">
  <a href="https://drive.google.com/file/d/1S2_kyNSOYzeWbUtx2QxdBoIYhSd6p00n/view?usp=drivesdk">
    <img src="assets/pitch.png" alt="Watch the project pitch on Google Drive" width="560">
  </a>
  <br>
  <sub>Project pitch (4min53s, in Portuguese). Click to watch it on Google Drive.</sub>
</p>

| Material | Files |
|---|---|
| Final paper, 18 pages | [PDF](projeto-pesquisa/artigo-final.pdf) · [LaTeX source](projeto-pesquisa/latex) |
| Pitch | [video](videos/pitch.mp4) · [slides](slides/pitch.pdf) |
| Seminar | [slides in PDF](slides/seminario.pdf) · [slides in PPTX](slides/seminario.pptx) |
| Partial deliverables | [literature survey, critical review, flowcharts and parts 1 to 4](entregas-parciais) |
| Synthetic simulation | [`simulacao_sintetica.py`](simulacao_sintetica.py) |

## How to reproduce

**Simulation** (Table 6 and Figure 5 of the paper). It requires Python 3.10 or newer. The seed is fixed, so the values are the same on every run:

```bash
pip install -r requirements.txt
python simulacao_sintetica.py
```

The output is Table 6 itself. With `--json results.json`, the values are also written to a file.

**Tests.** They read Table 6 and Figure 5 from the LaTeX source and compare them with the simulation. They also check the seven scenarios, the README tables and the figures. GitHub runs them on every push, on Linux, macOS and Windows:

```bash
python tests/teste_simulacao.py
```

To generate the README figures again (the chart uses the values from the simulation):

```bash
python assets/gerar_figuras.py
```

**Paper.** Import the [`projeto-pesquisa/latex`](projeto-pesquisa/latex) folder into Overleaf and compile `main.tex`, or use a local LaTeX installation:

```bash
cd projeto-pesquisa/latex
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

## Repository structure

```text
.
├── projeto-pesquisa/         final paper in PDF and its LaTeX source
├── entregas-parciais/        partial deliverables of the semester
├── slides/                   pitch and seminar slides
├── videos/                   pitch video
├── assets/                   README images and the figures script
├── tests/                    compares the simulation with the paper
├── simulacao_sintetica.py    simulation behind Table 6 and Figure 5
├── requirements.txt          simulation dependency
├── CITATION.cff              citation metadata
├── LICENSE                   GNU GPL v3.0 (code)
└── LICENSE-CC-BY-4.0         Creative Commons BY 4.0 (paper, slides, video and texts)
```

## Authors

- **João Augusto Moreira Cunha** ([@JoaoAugusto26](https://github.com/JoaoAugusto26))
- **Filipe Augusto Silva Maia**

**Professors:** Maury Meirelles Gouvea Junior, João Pedro Santos Pereira, Daniel de Oliveira Capanema and Humberto Torres Marques Neto.

Developed by the two authors for the course *Trabalho Interdisciplinar III: Pesquisa Aplicada* (Interdisciplinary Project III: Applied Research), in the Computer Science program at PUC Minas, Brazil (second semester of 2026). This repository is a copy of the original course repository, with the commit history preserved and the files renamed.

## How to cite

Use the **Cite this repository** button on the side of the repository page, or the reference below:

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

## License

This repository uses two licenses:

| Content | License |
|---|---|
| Code: `simulacao_sintetica.py`, `assets/gerar_figuras.py` and `tests` | [GNU GPL v3.0](LICENSE) |
| Paper and its LaTeX source, partial deliverables, slides, video, images and texts | [Creative Commons Attribution 4.0 (CC BY 4.0)](LICENSE-CC-BY-4.0) |

In practice, you may reuse and adapt the texts and figures as long as you credit the authors (see [How to cite](#how-to-cite)). Anyone who distributes the code, modified or not, must keep it under the GPL v3.0.

The SBC template files in `projeto-pesquisa/latex` (`sbc-template.sty`, `sbc.bst` and `caption2.sty`) belong to third parties and follow their authors' terms.
