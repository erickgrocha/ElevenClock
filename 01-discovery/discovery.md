# 01 — Discovery: Identificação e Compreensão do ElevenClock

## 1. Identificação Geral

| Item | Descrição | Evidência no Repositório |
|---|---|---|
| **Software** | ElevenClock | [README-ElevenClock-original.md](./README-ElevenClock-original.md) |
| **Repositório original** | https://github.com/marticliment/ElevenClock | — |
| **Versão analisada** | `4.4.1.1` (código interno `4.411`) | [elevenclock/versions.py](../elevenclock/versions.py) |
| **Licença** | GNU General Public License v3.0 (GPL-3.0) *(com inconsistência no README original, que cita Apache License 2.0)* | [LICENSE](../LICENSE) e [README original](./README-ElevenClock-original.md#L8) |
| **Situação do upstream** | Arquivado em 10/09/2025 (somente leitura) | Histórico do repositório |

---

## 2. Problema que o Software Resolve

Ao lançar o Windows 11 (2021), a Microsoft removeu personalizações da barra de tarefas relacionadas ao relógio do sistema:

- O relógio nativo do Windows 11 deixou de oferecer personalização direta (como segundos, formato livre e aparência).
- O relógio deixou de ser exibido nas barras de tarefas de monitores secundários.

O ElevenClock resolve esse problema criando janelas de relógio personalizáveis sobre a barra de tarefas em todos os monitores conectados ([README original](./README-ElevenClock-original.md#L8-L12)).

---

## 3. Público-Alvo e Principais Usuários

- **Usuários de Windows 11 com múltiplos monitores**, que precisam acompanhar data e hora sem olhar apenas para o monitor principal.
- **Usuários que personalizam a exibição de data e hora e a aparência** da barra de tarefas (formatos livres, fontes, cores, posicionamento, ações de clique).
- **Usuários internacionais** (suporte a 42 arquivos de idioma em [`elevenclock/lang/`](../elevenclock/lang)).

---

## 4. Principais Funcionalidades

Conforme levantamento do código e apresentação do trabalho:

1. **Múltiplos monitores:** exibição e configuração independente de relógios por monitor (`loadClocks()` em [`elevenclock/__init__.py`](../elevenclock/__init__.py#L179-L202), `CustomSettings` em [`elevenclock/settings.py`](../elevenclock/settings.py#L3361-L3455) e bloqueio de monitores via `BlacklistedMonitors`).
2. **Data e hora:** formatos personalizados (`CustomClockStrings`), exibição de segundos, dias da semana, número da semana, fusos horários adicionais no tooltip (`CustomToolTip`) e expressões de deslocamento (`{x±y}` e `({sec±N})`).
3. **Aparência:** alteração de fonte, tamanho, cores de texto/fundo, alinhamento, tamanho fixo e posicionamento (esquerda/direita/topo/base).
4. **Comportamento:** ações configuráveis de clique simples, duplo clique e clique do meio, ocultação ou transparência sobre aplicativos em tela cheia (`TheresAWindowInFullscreen()`) e acompanhamento do auto-ocultar da barra de tarefas.
5. **Sincronização:** atualização opcional da hora pela internet (`loadInternetTimeOffset()` em [`elevenclock/__init__.py`](../elevenclock/__init__.py#L1474-L1497)).
6. **Ferramentas adicionais:** menu de contexto (`TaskbarIconTray`), atalhos para recursos do Windows (Gerenciador de Tarefas, Configurações de Data/Hora e Notificações), exportação/importação de configurações (`.esf`) e verificação automática de atualizações com validação SHA-256 (`updateIfPossible()`).

---

## 5. Tecnologias Utilizadas

Conforme apresentado nos slides e confirmado no código:

| Tecnologia | Papel no Projeto | Evidência |
|---|---|---|
| **Python 3 (≥ 3.11)** | Linguagem de programação principal | [build.cmd](../build.cmd#L38), [Basic health check.yml](../.github/workflows/Basic%20health%20check.yml#L22-L25) |
| **PySide6 (Qt 6.6.0)** | Desenvolvimento da interface gráfica e widgets de relógio | [requirements.txt](../requirements.txt#L2) |
| **PyWin32 / ctypes** | Integração com APIs do Windows (Registro, janelas `Shell_TrayWnd`, DWM, WNF) | [requirements.txt](../requirements.txt#L8), [elevenclock/external/](../elevenclock/external) |
| **keyboard** *(citado como PyAutoGUI nos slides)* | Simulação de atalhos de teclado nas ações de clique (ex.: `Win+N`, `Win+D`) | [requirements.txt](../requirements.txt#L3), [elevenclock/__init__.py](../elevenclock/__init__.py#L800) |
| **psutil** | Monitoramento de memória do processo (`<= 250 MB`) | [requirements.txt](../requirements.txt#L4), [elevenclock/__init__.py](../elevenclock/__init__.py#L184-L185) |
| **PyInstaller (5.13.0) + Inno Setup** | Geração do executável e do instalador Windows | [requirements.txt](../requirements.txt#L1), [build.cmd](../build.cmd#L62-L110), [ElevenClock.iss](../ElevenClock.iss) |

> *Observação de verificação no código:* além das dependências principais listadas acima, [`requirements.txt`](../requirements.txt) inclui `pytz`, `win32mica` e `winshell`. Nos slides da apresentação foi mencionado `PyAutoGUI`, porém a biblioteca efetivamente declarada e importada no código é `keyboard`.

---

## 6. Personas e Jobs to Be Done (JTBD)

### Persona 1 — Desenvolvedor (Evidência: Issue #1320 e suporte multimonitor)
- **Contexto:** Desenvolve utilizando múltiplos monitores, precisa acompanhar horários durante o trabalho e sente falta de visualizar o relógio em todas as barras de tarefas.
- **JTBD:** *Quando estou trabalhando com vários monitores, quero visualizar o horário em cada tela, para acompanhar o tempo sem precisar mudar de janela ou olhar para outro monitor.*
- **Evidências:** [README original](./README-ElevenClock-original.md#L58), `loadClocks()` em [`elevenclock/__init__.py`](../elevenclock/__init__.py#L198-L201) e `CustomSettings` em [`elevenclock/settings.py`](../elevenclock/settings.py#L3361).

### Persona 2 — Usuário que gosta de personalização
- **Contexto:** Utiliza Windows 11 no computador pessoal e gosta de ter liberdade para personalizar o sistema de acordo com suas preferências.
- **JTBD:** *Quando estou utilizando meu computador, quero personalizar a aparência e as informações exibidas pelo relógio, para deixar o sistema mais adequado às minhas preferências.*
- **Evidências:** 12 seções de configuração em [`elevenclock/settings.py`](../elevenclock/settings.py#L102-L896), incluindo formatos personalizados (`CustomClockStrings`), cores, fontes e posicionamento.

---

## 7. Visão Geral da Estrutura do Código

| Caminho | Responsabilidade |
|---|---|
| [`elevenclock/__init__.py`](../elevenclock/__init__.py) | Ponto de entrada, `QApplication`, classes `Clock`, `Label`, `CustomToolTip`, `CopilotButton`, `ProgressbarAnimationHandler`, controle de instância única e atualizador |
| [`elevenclock/settings.py`](../elevenclock/settings.py) | Janela de configurações globais (`SettingsUI`), configurações por monitor (`CustomSettings`), anúncios (`QAnnouncements`) e widgets `QSettings*` |
| [`elevenclock/tools.py`](../elevenclock/tools.py) | Persistência em `~/.elevenclock/`, tradução `_()`, leitura do Registro, `KillableThread`, menu da bandeja (`TaskbarIconTray`) e reexportação de `expression_utils` |
| [`elevenclock/expression_utils.py`](../elevenclock/expression_utils.py) | Lógica pura de processamento de expressões personalizadas de data/hora e offsets *(módulo extraído na evolução proposta)* |
| [`elevenclock/welcome.py`](../elevenclock/welcome.py) | Assistente de primeira execução (`WelcomeWindow`) |
| [`elevenclock/globals.py`](../elevenclock/globals.py) | Estado global compartilhado e lista de configurações (`settingsList`) |
| [`elevenclock/external/`](../elevenclock/external) | Módulos Win32/terceiros (`WnfReader.py`, `blurwindow.py`, `FramelessWindow.py`, `timezones.py`) |
| [`elevenclock/lang/`](../elevenclock/lang) | Utilitários e arquivos JSON de tradução |
| [`elevenclock/data/`](../elevenclock/data) | Listas geradas de contribuidores e créditos de tradução |
| [`scripts/`](../scripts) | Scripts de versionamento, geração de release e sincronização com Tolgee |
