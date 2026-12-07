# TP CSI412 — Software Archaeology: ElevenClock

Trabalho Prático da disciplina **CSI412 — Engenharia de Software I** (Universidade Federal de Ouro Preto — UFOP / ICEA / DECSI, Semestre 2026/2).

## Identificação

- **Trabalho:** TP CSI412 — Software Archaeology (*Investigando, compreendendo e evoluindo um software livre*)
- **Disciplina:** CSI412 — Engenharia de Software I
- **Integrante:** Erick Gonçalves Rocha *(caso haja segundo integrante da dupla, preencher manualmente)*
- **Software analisado:** ElevenClock (versão `4.4.1.1`, código interno `4.411`)
- **Repositório original:** https://github.com/marticliment/ElevenClock
- **Licença do software analisado:** GNU General Public License v3.0 ([LICENSE](./LICENSE)) *(ver análise da inconsistência com o README original em [07-etica/etica-e-responsabilidade.md](./07-etica/etica-e-responsabilidade.md))*

---

## Objetivo do Trabalho

Investigar o **ElevenClock** com base em evidências concretas do código-fonte, documentação, issues, pull requests, releases e histórico Git, compreendendo sua arquitetura, requisitos, processo de desenvolvimento e aspectos éticos, para então propor e implementar experimentalmente uma evolução no software.

---

## Resumo da Proposta de Evolução

A evolução proposta e implementada atende à **Issue #1399** (*"[BUG] Zero padding is disabled when offset is applied"*), que relata a perda de zeros à esquerda ao aplicar operações aritméticas em formatos personalizados de data e hora (por exemplo, `{%W-1}` na semana `10` resultando em `9` em vez de `09`).

- Foi identificada a limitação da tentativa anterior do upstream (PR `#1434`), que concatenava `"0"` quando o primeiro operando começava com `"0"` (gerando regressões como `09 + 1 -> 010` e falhando em `10 - 1 -> 09`).
- A lógica pura de processamento de expressões foi extraída de [`elevenclock/tools.py`](./elevenclock/tools.py) para o novo módulo [`elevenclock/expression_utils.py`](./elevenclock/expression_utils.py), preservando a largura original do especificador `strftime` antes da operação aritmética sem alterar a semântica existente.
- Foram criados **17 testes automatizados** em [`tests/test_expressions.py`](./tests/test_expressions.py) usando `unittest`, validados em conjunto com execução manual no Windows 11.

---

## Principais Atividades Realizadas

1. **Discovery:** levantamento de problema, público-alvo, funcionalidades, tecnologias, licença, versão e definição de personas/JTBD ([01-discovery/](./01-discovery/discovery.md)).
2. **Processo e Evolução:** análise de marcos históricos do projeto e comparação crítica com Desenvolvimento Incremental, Reuso e Desenvolvimento Ágil ([02-processo/](./02-processo/processo-e-evolucao.md)).
3. **Requisitos:** reconstrução de 4 requisitos funcionais, 4 requisitos não funcionais com evidências e 4 histórias de usuário com cenários de teste ([03-requisitos/](./03-requisitos/requisitos-e-historias.md)).
4. **Modelagem UML:** elaboração dos diagramas de contexto, classes, pacotes, atividades e sequência com mapeamento para elementos concretos do código ([04-uml/](./04-uml/diagramas-uml.md)).
5. **Proposta de Evolução:** análise da issue `#1399` e do PR `#1434`, definição do MVP e análise de impacto ([05-evolucao/](./05-evolucao/proposta-evolucao.md)).
6. **Implementação Experimental:** criação de `elevenclock/expression_utils.py`, integração em `elevenclock/tools.py`, criação de 17 testes automatizados e validação manual no Windows 11 ([06-implementacao/](./06-implementacao/implementacao.md)).
7. **Ética e Responsabilidade:** discussão sobre licenciamento e privacidade/uso de dados ([07-etica/](./07-etica/etica-e-responsabilidade.md)).
8. **Registro de Uso de IA:** documentação das ferramentas Claude, Antigravity e ChatGPT, objetivos, prompts disponíveis, resultados utilizados/descartados e verificações ([08-ia/ia.md](./08-ia/ia.md)).
9. **Apresentação:** slides da apresentação do trabalho ([09-apresentacao/apresentacao-tp-csi412.pdf](./09-apresentacao/apresentacao-tp-csi412.pdf)).

---

## Estrutura de Diretórios do Repositório

```text
/
├── README.md                          # Apresentação do trabalho (TP CSI412)
├── 01-discovery/                      # Identificação do software, personas, JTBD e README original
│   ├── discovery.md
│   └── README-ElevenClock-original.md
├── 02-processo/                       # Evolução histórica e análise de processos de software
│   └── processo-e-evolucao.md
├── 03-requisitos/                     # Requisitos funcionais, não funcionais e histórias de usuário
│   └── requisitos-e-historias.md
├── 04-uml/                            # Diagramas UML e correspondências com o código
│   └── diagramas-uml.md
├── 05-evolucao/                       # Issue #1399, análise do problema, MVP e impacto
│   └── proposta-evolucao.md
├── 06-implementacao/                  # Detalhes da intervenção, testes e validação manual
│   └── implementacao.md
├── 07-etica/                          # Questões éticas (licenciamento, privacidade e sustentabilidade)
│   └── etica-e-responsabilidade.md
├── 08-ia/                             # Registro do uso de inteligência artificial
│   └── ia.md
├── 09-apresentacao/                   # Slides da apresentação do trabalho
│   └── apresentacao-tp-csi412.pdf
├── elevenclock/                       # Código-fonte do ElevenClock (inclui expression_utils.py)
├── tests/                             # Suíte de testes automatizados (test_expressions.py)
├── scripts/                           # Scripts de build, versão e traduções do projeto original
├── media/                             # Recursos de mídia do projeto original
├── misc/                              # Arquivos auxiliares do projeto original
├── LICENSE                            # Licença GPL-3.0
└── requirements.txt                   # Dependências Python do projeto
```

---

## Instruções para Executar a Intervenção e os Testes

### Pré-requisitos
- **Sistema operacional para execução completa da interface:** Windows 11.
- **Python:** 3.11 ou superior.

### 1. Configurar ambiente virtual e dependências (Windows / PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Executar os testes automatizados

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

*(A suíte em [`tests/test_expressions.py`](./tests/test_expressions.py) importa apenas [`elevenclock/expression_utils.py`](./elevenclock/expression_utils.py) e utiliza `unittest` da biblioteca padrão, podendo ser executada de forma isolada.)*

### 3. Executar o ElevenClock com a intervenção (Windows 11)

```powershell
.\venv\Scripts\python.exe C:\ws-Phyton\ElevenClock\elevenclock\__init__.py --settings
```

*(Na janela de configurações, acesse **Configurações de Data e Hora** → **Definir um formato personalizado de data e hora** e teste expressões como `{%W-1}`, `{%d+3}` ou `{09+1}` na prévia e no relógio da barra de tarefas após clicar em **Aplicar**.)*
