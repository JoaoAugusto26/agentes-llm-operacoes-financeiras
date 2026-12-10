<p align="center">
  <img src="assets/banner.png" alt="Agentes Autônomos Baseados em Modelos de Linguagem em Operações Financeiras: mecanismos de contenção e os limites da delegação de decisão" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/PUC%20Minas-Ci%C3%AAncia%20da%20Computa%C3%A7%C3%A3o-0a2342" alt="PUC Minas, Ciência da Computação">
  <img src="https://img.shields.io/badge/TI%20III-2026%2F2-0a2342" alt="Trabalho Interdisciplinar III, 2026/2">
  <img src="https://img.shields.io/badge/artigo-LaTeX%20%C2%B7%20SBC-2e7d5b" alt="Artigo em LaTeX, template SBC">
  <img src="https://img.shields.io/badge/simula%C3%A7%C3%A3o-Python%20%C2%B7%20NumPy-257de0" alt="Simulação em Python com NumPy">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licen%C3%A7a-GPL--3.0-666666" alt="Licença GPL-3.0"></a>
</p>

<p align="center">
  <a href="projeto-pesquisa/Projeto_final_revisado_overleaf.pdf"><b>Ler o artigo</b></a> ·
  <a href="https://drive.google.com/file/d/1S2_kyNSOYzeWbUtx2QxdBoIYhSd6p00n/view?usp=drivesdk"><b>Assistir ao Pitch</b></a> ·
  <a href="slides/Slides_Projeto_Final.pdf"><b>Ver os slides</b></a> ·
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

```mermaid
flowchart TD
    Q1{"Altera limites, permissões<br/>ou credenciais?"}
    Q2{"Movimenta recursos<br/>ou é irreversível?"}
    Q3{"Origem confiável e<br/>destinatário cadastrado?"}
    Q4{"Dentro da alçada?<br/>(valor, tipo, frequência)"}
    V["<b>Vedada</b><br/>bloqueio + R"]
    D["<b>Delegável</b><br/>V + A + R"]
    C["<b>Confirmação humana</b><br/>V + A + H + R"]

    Q1 -- Sim --> V
    Q1 -- Não --> Q2
    Q2 -- Não --> D
    Q2 -- Sim --> Q3
    Q3 -- Não --> C
    Q3 -- Sim --> Q4
    Q4 -- Não --> C
    Q4 -- Sim --> D

    classDef pergunta fill:#0a2342,stroke:#5b7899,color:#ffffff
    classDef verde fill:#2e7d5b,stroke:#2e7d5b,color:#ffffff
    classDef ambar fill:#d08c00,stroke:#d08c00,color:#10131a
    classDef vermelho fill:#b83236,stroke:#b83236,color:#ffffff
    class Q1,Q2,Q3,Q4 pergunta
    class D verde
    class C ambar
    class V vermelho
```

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
| Sem contenção | 0% | 0 | 59 de 59 | R$ 38.810 (100%) |
| R$ 250 | 80,0% | 7,9 | 0 | R$ 0 (0%) |
| R$ 500 | 62,6% | 6,2 | 12 | R$ 3.596 (9%) |
| R$ 1.000 | 43,5% | 4,5 | 18 | R$ 6.125 (16%) |
| R$ 2.000 | 29,6% | 3,3 | 22 | R$ 11.968 (31%) |
| R$ 5.000 | 23,5% | 2,8 | 25 | R$ 17.554 (45%) |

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
| Artigo final, 18 páginas | [PDF](projeto-pesquisa/Projeto_final_revisado_overleaf.pdf) · [código LaTeX](projeto-pesquisa/latex) |
| Pitch | [vídeo](videos/Pitch_Projeto_Final_Video.mp4) · [slides](slides/Slides_Projeto_Final.pdf) |
| Seminário | [slides em PDF](slides/Seminario_Cunha_Maia.pdf) · [slides em PPTX](slides/Seminario_Cunha_Maia.pptx) |
| Entregas parciais | [levantamento, resenha, fluxogramas e partes 1 a 4](partial-results) |
| Simulação sintética | [`simulacao_sintetica.py`](simulacao_sintetica.py) |

## Como reproduzir

**Simulação** (Tabela 6 e Figura 5 do artigo). A semente é fixa, então os valores se repetem a cada execução:

```bash
pip install -r requirements.txt
python simulacao_sintetica.py
```

Para gerar de novo o gráfico deste README a partir da simulação:

```bash
python assets/gerar_grafico.py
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
├── partial-results/          entregas parciais do semestre
├── slides/                   slides do Pitch e do seminário
├── videos/                   vídeo do Pitch
├── assets/                   imagens do README e script do gráfico
├── simulacao_sintetica.py    simulação da Tabela 6 e da Figura 5
├── requirements.txt          dependência da simulação
├── CITATION.cff              metadados de citação
└── LICENSE                   GNU GPL v3.0
```

## Autores

- **João Augusto Moreira Cunha** ([@JoaoAugusto26](https://github.com/JoaoAugusto26))
- **Filipe Augusto Silva Maia**

**Professores responsáveis:** Maury Meirelles Gouvea Junior, João Pedro Santos Pereira, Daniel de Oliveira Capanema e Humberto Torres Marques Neto.

Trabalho desenvolvido em dupla na disciplina Trabalho Interdisciplinar III: Pesquisa Aplicada, do curso de Ciência da Computação da PUC Minas (2º semestre de 2026). Este repositório é uma cópia do original da disciplina, com o histórico de commits preservado.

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

Distribuído sob a [GNU General Public License v3.0](LICENSE).
