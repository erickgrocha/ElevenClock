# 02 — Processo de Desenvolvimento e Evolução do Software

## 1. Visão Quantitativa do Histórico

Dados verificados no histórico Git do repositório (entre setembro de 2021 e setembro de 2025, antes do arquivamento em 10/09/2025):

- **Total de commits (upstream até `f967218`):** 2.389 commits.
- **Tags/releases:** 85 tags (da versão `1.0` até `4.4.1.1`).
- **Concentração temporal:** cerca de 80% dos commits ocorreram entre 2021 e 2022 (`784` em 2021 e `1.117` em 2022), com redução gradual nos anos seguintes (`362` em 2023, `106` em 2024 e `20` em 2025).
- **Concentração de autoria:** aproximadamente 77% dos commits foram feitos pelo mantenedor principal (`marticliment`).

---

## 2. Três Acontecimentos Relevantes da Evolução

### Acontecimento 1 — Nascimento e crescimento inicial rápido (2021)
- A versão `1.0` (19/09/2021) nasceu como um único arquivo [`elevenclock/__init__.py`](../elevenclock/__init__.py) com **143 linhas**.
- Em poucas semanas de evolução intensa (outubro de 2021, lançamento do Windows 11), novas versões foram publicadas em ritmo acelerado até o sistema atingir milhares de linhas e múltiplos módulos (`settings.py`, `tools.py`, `welcome.py`).
- **Evidência:** `git show 1.0:elevenclock/__init__.py` e histórico de tags (`git tag`).

### Acontecimento 2 — Mudança arquitetural para Qt 6 (setembro de 2022)
- O projeto migrou da biblioteca `PyQt5` para `PySide6` (Qt 6) no commit `26ebf7e` (*"Switch to Qt6"*, 07/09/2022), alterando 13 arquivos.
- Posteriormente, o projeto também avançou para exigir Python ≥ 3.11 (`build.cmd`, PR `#1042`).
- **Evidência:** commit `26ebf7e`, [requirements.txt](../requirements.txt) e [build.cmd](../build.cmd#L38).

### Acontecimento 3 — Relógio no segundo monitor e configuração separada por monitor (2022–2023)
- Em resposta à funcionalidade mais solicitada pela comunidade (Issue `#912`), o sistema passou a permitir um segundo relógio na barra e configurações individualizadas por monitor.
- A entrega ocorreu em incrementos (release `3.9.0` até `4.0.0`), introduzindo a classe `CustomSettings` em [`elevenclock/settings.py`](../elevenclock/settings.py#L3361) e prefixos de ambiente por relógio (`clock0_mon...`).
- **Evidência:** commits `165d9c0`, `9eeeb77`..`071c667` e classe `CustomSettings`.

---

## 3. Práticas de Desenvolvimento Observadas e Relação com Conceitos da Disciplina

A análise crítica do repositório relaciona as práticas reais do ElevenClock com **3 conceitos principais de processos de software**:

### 1. Desenvolvimento Incremental
- **O que se observa:** Novas funcionalidades foram adicionadas gradualmente ao longo de 85 tags/releases, sempre mantendo o software utilizável em cada entrega (de 143 linhas para mais de 9 mil linhas).
- **Evidências:** evolução das tags `1.0`, `2.0`, `3.9.0`, `4.0.0`, `4.4.1.1` e entrega em fases da Issue `#912`.
- **Análise crítica:** Os incrementos ocorreram sem refatoração arquitetural proporcional. Como consequência, houve acúmulo de dívida técnica: classes muito extensas (`Clock` com ~1.000 linhas em [`elevenclock/__init__.py`](../elevenclock/__init__.py#L507-L1523) e `SettingsUI` com ~2.300 linhas em [`elevenclock/settings.py`](../elevenclock/settings.py#L43)), código duplicado para conversão de datas regionais e ausência de suíte de testes automatizados no projeto original.

### 2. Reuso
- **O que se observa:** O projeto apoia-se fortemente em frameworks e bibliotecas consolidadas (`PySide6`, `pywin32`, `psutil`, `pytz`, `winshell`, `keyboard`) e em módulos de terceiros adaptados na pasta [`elevenclock/external/`](../elevenclock/external) (`WnfReader.py`, `blurwindow.py`, `FramelessWindow.py`, `timezones.py`), além de serviços externos (Tolgee para traduções, GitHub Releases, `worldtimeapi.org`).
- **Evidências:** [requirements.txt](../requirements.txt) e cabeçalhos de origem em [`elevenclock/external/`](../elevenclock/external).
- **Análise crítica:** O reuso acelerou o desenvolvimento em recursos complexos do Windows (como leitura WNF via `ntdll` e efeito acrílico DWM). Por outro lado, arquivos copiados manualmente não recebem correções automáticas dos projetos de origem (como a tabela de fusos horários estática em `timezones.py`) e exigem atenção às licenças dos trechos reutilizados.

### 3. Desenvolvimento Ágil
- **O que se observa:** Ciclos curtos de entrega (releases frequentes, versões `beta` e `rc`), colaboração contínua com a comunidade via templates estruturados de issues e Pull Requests ([`.github/ISSUE_TEMPLATE/`](../.github/ISSUE_TEMPLATE)), e automações de CI ([`.github/workflows/`](../.github/workflows)) para verificação de compilação (`Basic health check.yml`), análise estática (`codeql-analysis.yml`) e validação de traduções (`translations-test.yml`).
- **Evidências:** 481 PRs fechados no upstream, 237 PRs de tradução via Tolgee, templates YAML de issues e workflows no GitHub Actions.
- **Análise crítica:** Apesar da agilidade e abertura à comunidade, o desenvolvimento seguiu um fluxo concentrado na branch `main` (*trunk-based*) com forte dependência de um único mantenedor (77% dos commits, fator ônibus igual a 1). Quando o mantenedor reduziu a atividade, issues aceitas como `ready-to-go` (incluindo a `#1399`) e PRs permaneceram abertos até o arquivamento. Além disso, não havia práticas de TDD ou testes automatizados executados no CI.

### Modelos que não se aplicam ao projeto
- Modelos formais como **Scrum**, **Modelo Spotify**, **RUP** ou **Cascata** não se aplicam integralmente ao ElevenClock: não há sprints formais, cerimônias, papéis definidos, squads ou fases documentadas em cascata. Os rótulos do GitHub (`triage`, `ready-to-go`) funcionam apenas como um backlog informal.
