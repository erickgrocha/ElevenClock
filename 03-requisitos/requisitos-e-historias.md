# 03 — Requisitos do Software e Histórias de Usuário

Os requisitos e histórias de usuário abaixo foram reconstruídos com base nas funcionalidades reais observadas no ElevenClock, acompanhados de suas evidências concretas no repositório e nos slides da apresentação.

---

## 1. Requisitos Funcionais (RF)

| ID | Requisito | Evidência Concreta |
|---|---|---|
| **RF01** | Exibir um relógio sobre a barra de tarefas de cada monitor conectado, exceto nos monitores bloqueados pelo usuário. | Classe `Clock` e função `loadClocks()` em [`elevenclock/__init__.py`](../elevenclock/__init__.py#L179-L202); bloqueio por `BlacklistedMonitors` em [`elevenclock/__init__.py`](../elevenclock/__init__.py#L558-L563) e ação *"Blacklist this monitor"* em [`elevenclock/tools.py`](../elevenclock/tools.py#L495). |
| **RF02** | Ocultar o relógio ou deixá-lo transparente quando houver aplicativo em tela cheia. | `mainClockLoop()` e `TheresAWindowInFullscreen()` em [`elevenclock/__init__.py`](../elevenclock/__init__.py#L1184-L1288); opções `DisableHideOnFullScreen` e `TransparentClockWhenInFullscreen`. |
| **RF03** | Permitir configurações individuais por relógio e clonar o estilo de outro relógio. | Classe `CustomSettings` e função `importPreferences()` (*"Clone style from another clock"*) em [`elevenclock/settings.py`](../elevenclock/settings.py#L3361-L3455); ação *"Settings for this clock"* em [`elevenclock/tools.py`](../elevenclock/tools.py#L490-L491). |
| **RF04** | Exportar, importar e redefinir as configurações em arquivo `.esf`. | Botões e rotinas de exportação, importação e reset em [`elevenclock/settings.py`](../elevenclock/settings.py#L780-L822). |

---

## 2. Requisitos Não Funcionais (RNF)

| ID | Categoria | Requisito | Evidência Concreta |
|---|---|---|---|
| **RNF01** | Compatibilidade | Funcionar no Windows 11 e utilizar Python 3.11 ou superior. | [README original](../01-discovery/README-ElevenClock-original.md#L8), verificação `--min-version "3.11.0"` em [`build.cmd`](../build.cmd#L38) e `SetProcessDpiAwareness` em [`elevenclock/__init__.py`](../elevenclock/__init__.py#L6). |
| **RNF02** | Segurança | Verificar se o instalador baixado é íntegro, comparando seu hash SHA-256 com o valor publicado. | Função `updateIfPossible()` em [`elevenclock/__init__.py`](../elevenclock/__init__.py#L107-L152) e publicação de checksum na geração de release ([`scripts/generate_release.py`](../scripts/generate_release.py#L19-L50)). |
| **RNF03** | Internacionalização | Interface em 42 idiomas, com fallback para inglês quando faltar tradução. | 42 arquivos `lang_*.json` e mapeamento em [`elevenclock/lang/languages.py`](../elevenclock/lang/languages.py); funções `_()` e `eng_()` em [`elevenclock/tools.py`](../elevenclock/tools.py#L65-L84). |
| **RNF04** | Confiabilidade | Evitar múltiplas instâncias, registrar falhas e retomar o funcionamento após a suspensão do computador. | Controle por lockfile em `isElevenClockRunningThread()` ([`elevenclock/__init__.py`](../elevenclock/__init__.py#L285-L334)), registro de exceções/crash handler (`report()` em [`tools.py`](../elevenclock/tools.py#L113-L118) e [`__init__.py`](../elevenclock/__init__.py#L2003-L2036)) e reinício após suspensão em `checkIfWokeUpThread()` ([`__init__.py`](../elevenclock/__init__.py#L340-L346)). |

> *Nota técnica verificada no código:* os slides de requisitos citam a retomada pós-suspensão junto ao controle de falhas (referenciando `WM_POWERBROADCAST` em nota de apresentação); na implementação atual do repositório, a detecção de retorno da suspensão é realizada por salto de relógio em `checkIfWokeUpThread()` (`__init__.py:340-346`) quando `PreventSleepFailure` está habilitado.

---

## 3. Histórias de Usuário e Cenários de Teste

### HU1 — Exibir relógio em monitores secundários
> **Como** usuário que utiliza múltiplos monitores, **quero** visualizar o relógio nas barras de tarefas de todas as telas, **para** acompanhar o horário sem precisar olhar apenas para o monitor principal.

- **Cenário 1 — Dois monitores:**
  - **Dado** que o computador possui dois monitores conectados;
  - **Quando** o ElevenClock for iniciado;
  - **Então** deverá exibir um relógio em cada monitor.
- **Cenário 2 — Apenas um monitor:**
  - **Dado** que o computador possui apenas um monitor conectado;
  - **Quando** o ElevenClock for iniciado;
  - **Então** deverá exibir somente um relógio.

---

### HU2 — Ocultar relógio em tela cheia
> **Como** usuário, **quero** que o relógio seja ocultado quando um jogo estiver em tela cheia, **para** não atrapalhar minha experiência.

- **Cenário 1 — Ocultação ativada:**
  - **Dado** que a ocultação está ativada;
  - **Quando** abro um jogo em tela cheia;
  - **Então** o relógio desaparece.
- **Cenário 2 — Ocultação desativada:**
  - **Dado** que a ocultação está desativada;
  - **Quando** abro um jogo em tela cheia;
  - **Então** o relógio permanece visível.

---

### HU3 — Zero à esquerda nos formatos personalizados *(Issue #1399 — Evolução)*
> **Como** usuário que personaliza o formato do relógio, **quero** que os números mantenham o zero à esquerda, **para** preservar a padronização da exibição.

- **Cenário 1 — Resultado menor que 10:**
  - **Dado** que o usuário utiliza um deslocamento no número da semana (ex.: `{%W-1}` na semana 10 ou `{%W+1}` na semana 01);
  - **Quando** o resultado for `2` (ou `9` em especificador de 2 dígitos);
  - **Então** o relógio deverá exibir `02` (ou `09`), e não `2` (ou `9`).
- **Cenário 2 — Resultado igual ou maior que 10:**
  - **Dado** que o usuário utiliza um deslocamento no número da semana (ex.: `{%W+1}` na semana 09);
  - **Quando** o resultado for `10`;
  - **Então** o relógio deverá exibir `10`, e não `010`.

---

### HU4 — Escolher a fonte do horário
> **Como** usuário, **quero** escolher entre utilizar o horário local do computador ou sincronizar a hora pela internet, **para** manter a exibição conforme minha necessidade.

- **Cenário 1 — Horário local:**
  - **Dado** que a sincronização pela internet está ativada;
  - **Quando** seleciono o horário local;
  - **Então** o relógio deve utilizar a hora que já está configurada no meu computador.
- **Cenário 2 — Horário pela internet:**
  - **Dado** que o horário local está selecionado;
  - **Quando** ativo a sincronização pela internet;
  - **Então** o relógio deve utilizar o horário obtido pela internet.
