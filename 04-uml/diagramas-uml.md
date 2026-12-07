# 04 — Diagramas UML e Correspondência com o Código

Os cinco diagramas abaixo representam a arquitetura e o funcionamento real do ElevenClock, seguindo os slides da apresentação (Slides 14–21) e as evidências verificadas no código-fonte.

---

## 1. Diagrama de Contexto (Slide 14)

Representa o processo do ElevenClock em execução no Windows 11 e suas integrações com recursos locais do sistema operacional e serviços externos na Internet.

```mermaid
flowchart LR
    user(["Usuário do Windows 11"])
    ec["ElevenClock — processo Python + PySide6"]
    subgraph win["Windows 11 (máquina local)"]
        shell["Shell e barra de tarefas — janelas Shell_TrayWnd"]
        reg["Registro do Windows — tema, formatos regionais, barra"]
        wnf["WNF via ntdll — notificações e Assistente de Foco"]
        fs["Pasta ~/.elevenclock — configurações, idiomas, trava"]
        kbd["Teclado simulado e Lixeira — keyboard, winshell"]
    end
    subgraph net["Internet"]
        site["marticliment.com — versão, anúncios, relatório de erro"]
        ghrel["GitHub Releases — instalador .exe"]
        ghraw["raw.githubusercontent.com — arquivos de idioma"]
        wta["worldtimeapi.org — hora da Internet, HTTP"]
    end

    user -- "clica e configura" --> ec
    ec -- "desenha o relógio sobre" --> shell
    ec -- "lê" --> reg
    ec -- "lê" --> wnf
    ec -- "lê e grava" --> fs
    ec -- "envia atalhos" --> kbd
    ec -- "consulta" --> site
    ec -- "baixa" --> ghrel
    ec -- "baixa JSON" --> ghraw
    ec -- "consulta" --> wta
```

---

## 2. Diagrama de Classes (Slides 15–17)

Nos slides, o diagrama de classes apresenta a visão estrutural completa das classes próprias e de biblioteca (PySide6 / `threading.Thread`) e destaca a relação entre `Clock`, `Thread` e `KillableThread`.

```mermaid
classDiagram
    direction TB
    class QWidget
    class QLabel
    class QPushButton
    class QMainWindow
    class QSystemTrayIcon
    class Thread {
        +start()
        +run()
    }
    class Clock {
        +clockId: str
        +settingsEnvironment: str
        +IS_COVER: bool
        +IS_SECONDARY: bool
        +clockFormat: str
        +internetTimeOffset: float
        +TextUpdaterLoop: KillableThread
        +MainLoop: KillableThread
        +InternetTimeLoop: KillableThread
        +loadTimeFormat()
        +mainClockLoop()
        +updateTextLoop()
        +loadInternetTimeOffset()
        +checkAndUpdateBackground()
        +doClickAction(actions)
        +getSettings(s) bool
        +getSettingsValue(s) str
        +close() bool
    }
    class Label {
        +clicked: Signal
        +doubleClicked: Signal
        +middleClicked: Signal
        +enableNotifDot()
        +enableFocusAssistant()
        +disableClockIndicators()
    }
    class CustomToolTip {
        +show()
    }
    class CopilotButton
    class ProgressbarAnimationHandler {
        +startAnimation()
        +endAnimation()
    }
    class KillableThread {
        +shouldBeRuning: bool
        +start()
        +settrace_and_run()
        +globaltrace(frame, event, arg)
        +localtrace(frame, event, arg)
        +kill()
    }
    class TaskbarIconTray {
        +showMenu(clock)
        +execMenu(pos, clock)
        +applyStyleSheet()
    }
    class SettingsUI {
        +updateCheckBoxesStatus()
        +setSettings(s, v)
        +getSettings(s) bool
    }
    class CustomSettings {
        +clockId: str
        +changeState()
    }
    class QSettingsCheckBox {
        +setChecked(v)
        +isChecked() bool
    }
    class WelcomeWindow {
        +nextWidget()
        +previousWidget()
    }

    QWidget <|-- Clock
    QLabel <|-- Label
    QLabel <|-- CustomToolTip
    QPushButton <|-- CopilotButton
    Thread <|-- KillableThread
    QSystemTrayIcon <|-- TaskbarIconTray
    QMainWindow <|-- SettingsUI
    SettingsUI <|-- CustomSettings
    QMainWindow <|-- WelcomeWindow
    QWidget <|-- QSettingsCheckBox

    Clock *-- "1" Label : label
    Clock *-- "1" CustomToolTip : tooltip
    Clock *-- "0..1" CopilotButton : CopilotButton
    Clock *-- "0..1" ProgressbarAnimationHandler : AnimationHandler
    Clock *-- "3" KillableThread : laços
    Clock o-- "0..1" Clock : clockCover
    SettingsUI *-- "*" QSettingsCheckBox : opções
    TaskbarIconTray ..> Clock : showMenu
    TaskbarIconTray ..> CustomSettings : openClockSettings
```

---

## 3. Diagrama de Pacotes (Slides 18–19)

Representa a organização modular do pacote [`elevenclock/`](../elevenclock) e suas dependências internas e externas (incluindo o novo módulo `expression_utils.py` adicionado na evolução).

```mermaid
flowchart TB
    subgraph app["pacote elevenclock"]
        init["__init__.py — Inicialização e relógio"]
        settings["settings.py — Configurações"]
        welcome["welcome.py — Assistente inicial"]
        tools["tools.py — Utilitários"]
        exputils["expression_utils.py — Expressões e offsets"]
        glob["globals.py — Estado compartilhado"]
        versions["versions.py — Versão"]
        subgraph lang["subpacote lang"]
            langfiles["languages.py, lang_tools.py e lang_*.json"]
        end
        subgraph data["subpacote data"]
            datafiles["contributors.py e translations.py"]
        end
        subgraph external["subpacote external"]
            extfiles["FramelessWindow.py, WnfReader.py, blurwindow.py, timezones.py"]
        end
    end

    libs["Bibliotecas externas: PySide6, pywin32, win32mica, keyboard, psutil, pytz, winshell"]

    init -.-> settings
    init -.-> tools
    init -.-> glob
    init -.-> versions
    init -.-> external
    init -. "import tardio" .-> welcome
    settings -.-> tools
    settings -.-> glob
    settings -.-> data
    settings -.-> external
    welcome -.-> tools
    welcome -.-> external
    tools -.-> exputils
    tools -.-> glob
    tools -.-> versions
    tools -.-> lang
    tools -.-> external
    app -.-> libs
```

---

## 4. Diagrama de Atividades (Slide 20)

Representa o fluxo de inicialização e controle dos relógios por monitor executado em [`elevenclock/__init__.py`](../elevenclock/__init__.py).

```mermaid
flowchart TD
    inicio(["Início"])
    identificar["Identificar monitores conectados"]
    criar["Criar relógio para cada monitor"]
    permitido{"Monitor permitido?"}
    ignorar["Ignorar monitor"]
    carregar["Carregar configurações"]
    iniciar["Iniciar atualização do relógio"]
    exibir["Exibir relógio"]
    outro{"Há outro monitor?"}
    fim(["Fim"])

    inicio --> identificar --> criar --> permitido
    permitido -- "Não" --> ignorar --> outro
    permitido -- "Sim" --> carregar --> iniciar --> exibir --> outro
    outro -- "Sim" --> criar
    outro -- "Não" --> fim
```

---

## 5. Diagrama de Sequência (Slide 21)

Representa a interação inicial entre usuário, aplicação, monitor e instância de relógio ao abrir o aplicativo.

```mermaid
sequenceDiagram
    actor U as Usuário
    participant E as ElevenClock
    participant M as Monitor
    participant R as Relógio

    U->>E: Abre o aplicativo
    E->>M: Identifica os monitores
    M-->>E: Informa os monitores disponíveis
    E->>R: Cria o relógio
    R-->>E: Carrega as configurações
    E->>M: Exibe o relógio
    M-->>U: Mostra o relógio na tela
```

---

## 6. Correspondências Concretas com o Código

| Elemento nos Diagramas | Arquivo / Símbolo Concreto no Repositório |
|---|---|
| Função `loadClocks()` (Atividades / Contexto) | [`elevenclock/__init__.py`](../elevenclock/__init__.py#L179-L202) — identifica `app.screens()` e cria um `Clock` por monitor |
| Classe `Clock` (Classes / Atividades / Sequência) | [`elevenclock/__init__.py`](../elevenclock/__init__.py#L507-L1523) — implementa cada relógio na barra de tarefas |
| Método `loadTimeFormat()` (Classes / Atividades) | [`elevenclock/__init__.py`](../elevenclock/__init__.py#L988-L1063) — prepara o formato de data e hora |
| Método `mainClockLoop()` (Classes / Atividades) | [`elevenclock/__init__.py`](../elevenclock/__init__.py#L1194-L1298) — controla exibição, tela cheia e notificações |
| Composição `Clock` → 3 `KillableThread` (Classes, Slide 16) | `TextUpdaterLoop`, `MainLoop` e `InternetTimeLoop` em [`elevenclock/__init__.py`](../elevenclock/__init__.py#L977-L982); encerradas via `kill()` nas linhas [1425-1427](../elevenclock/__init__.py#L1425-L1427) |
| Classe `KillableThread(Thread)` (Classes, Slide 17) | [`elevenclock/tools.py`](../elevenclock/tools.py#L247-L270) — usa `sys.settrace` e `shouldBeRuning` para encerrar threads |
| Herança `SettingsUI` ← `CustomSettings` (Classes) | [`elevenclock/settings.py`](../elevenclock/settings.py#L43) e [`elevenclock/settings.py`](../elevenclock/settings.py#L3326) |
| Subpacote `external/WnfReader.py` (Contexto / Pacotes) | `ZwQueryWnfStateData`, `isFocusAssistEnabled()` e `getNotificationNumber()` em [`elevenclock/external/WnfReader.py`](../elevenclock/external/WnfReader.py#L23-L87), consumidos por `wnfDataThread()` em [`elevenclock/__init__.py`](../elevenclock/__init__.py#L238-L243) |
| Módulo `expression_utils.py` (Pacotes) | [`elevenclock/expression_utils.py`](../elevenclock/expression_utils.py), importado e reexportado em [`elevenclock/tools.py`](../elevenclock/tools.py#L153-L158) |
