# 08 — Seção de Inteligência Artificial

---

## 1. Claude

- **Ferramenta utilizada:** Claude (Anthropic).
- **Objetivo:** auxiliar na compreensão da lógica e arquitetura do ElevenClock, levantamento do histórico Git/issues/PRs e elaboração inicial dos diagramas UML.
- **Principais prompts utilizados:**
  1. `"Me ajude a analisar tudo desse projeto no GitHub [...] issues, pull requests, código-fonte, README e README de contribuidor"`.
  2. `"Gere um arquivo com os códigos dos diagramas UML para cada categoria solicitada na especificação do TP. Explique o motivo da escolha de cada diagrama e padronize todos com a paleta de cores azul-naval e verde-água, seguindo a identidade visual iniciada nos slides da apresentação."`
- **Resultados utilizados:**
  - Mapeamento inicial dos módulos de [`elevenclock/`](../elevenclock), histórico de evolução (commits, tags, mudança para Qt 6, Issue `#912`), levantamento das questões éticas (inconsistência `README.md` vs `LICENSE`, requisições externas) e base dos diagramas UML (contexto, classes e pacotes).
  - Geração dos primeiros diagramas UML, que serviram como base para a elaboração dos demais diagramas com auxílio do ChatGPT.
- **Resultados descartados ou ajustados:**
  - A proposta preliminar que unia a Issue `#1433` (`UseISOWeekNumber`, módulo `timeformat.py`, alterações na UI e traduções) foi **descartada** na definição final do trabalho, mantendo o foco exclusivo na **Issue #1399** com o módulo `elevenclock/expression_utils.py` e sem alterações na interface gráfica.
  - Modelos de processo não aplicáveis ao repositório (`Scrum`, `Spotify`, `RUP`, `Cascata`) foram descartados da apresentação principal, priorizando Desenvolvimento Incremental, Reuso e Desenvolvimento Ágil.
  - Diagramas de atividades e sequência foram adaptados nos slides para refletir diretamente o fluxo de criação/exibição de relógios por monitor em `elevenclock/__init__.py`.
- **Como as informações foram verificadas:**
  - Conferência direta das linhas e funções citadas em [`elevenclock/__init__.py`](../elevenclock/__init__.py), [`elevenclock/settings.py`](../elevenclock/settings.py), [`elevenclock/tools.py`](../elevenclock/tools.py), [`elevenclock/globals.py`](../elevenclock/globals.py) e [`LICENSE`](../LICENSE).
  - Conferência do histórico Git (`git log`, `git branch`, `git show`) e do diff do PR `#1434` e Issue `#1399` no GitHub.
  - Verificação das dependências reais em [`requirements.txt`](../requirements.txt) (onde consta `keyboard` no lugar de `PyAutoGUI`, citado nos slides).

---

## 2. Antigravity

- **Ferramenta utilizada:** Antigravity.
- **Objetivo:** analisar o código-fonte do repositório local, planejar e auxiliar na implementação da correção da issue `#1399`, criar o módulo [`elevenclock/expression_utils.py`](../elevenclock/expression_utils.py), elaborar os 17 testes automatizados em [`tests/test_expressions.py`](../tests/test_expressions.py), apoiar a execução/validação manual no Windows e auxiliar na organização do repositório.
- **Principais prompts utilizados** *(recuperados do histórico da sessão)*:
  1. `"Analise todo o reposotiorio do event clock e me mande um texto de como ele funciona"`
  2. `"Quero analisar e planejar uma correção para a issue #1399 do ElevenClock, sem modificar nenhum arquivo ainda..."`
  3. `"Quero implementar uma correção relacionada à issue #1399 do ElevenClock..."` seguido de `"Aprovo o planejamento. Pode iniciar a implementação na branch correcao-issue-1399... inclua testes de regressão para garantir que formatos personalizados mais complexos, especialmente aqueles que não envolvem os offsets, mantenham exatamente o comportamento anterior."`
  4. `"Preciso que você me auxilie a executar o ElevenClock no Windows para verificar se a correção funciona na aplicação real, não apenas nos testes automatizados."`
  5. `"Quero que você organize os arquivos do repositório do meu trabalho de Engenharia de Software I (TP CSI412 — Software Archaeology), seguindo as orientações do professor e o contexto detalhado abaixo, de modo que siga as regras do trabalho."`
- **Resultados utilizados:**
  - Análise do fluxo `evaluate_expression_string()` / `evaluate_simple_expression()` em `tools.py` e comparação com o diff real do PR `#1434`.
  - Implementação híbrida em [`elevenclock/expression_utils.py`](../elevenclock/expression_utils.py) e reexportação em [`elevenclock/tools.py`](../elevenclock/tools.py#L153-L158).
  - Suíte com 17 testes unitários (`unittest`) em [`tests/test_expressions.py`](../tests/test_expressions.py).
  - Diagnóstico da diferença entre `%w` (dia da semana `0`–`6`, 1 dígito) e `%W` (semana do ano `00`–`53`, 2 dígitos) durante o teste manual.
  - Estruturação dos documentos e `README.md` nas pastas `01-discovery/` a `08-ia/`.
- **Resultados descartados:**
  - A alternativa de utilizar `datetime.timedelta` antes do `strftime` para todos os offsets foi descartada na fase de planejamento por alterar a semântica aritmética existente (wrap-around de horas/semanas e ausência de suporte nativo para meses/anos).
  - A hipótese de adicionar `"%w": 2` em `ZERO_PADDED_WIDTHS` foi descartada após verificação de que `%w` representa o dia da semana sem zero à esquerda (`0`–`6`), e alterá-lo quebraria formatos como `%y%W.%w`.
- **Como as informações e resultados foram verificados:**
  - Execução de `.\venv\Scripts\python.exe -m unittest discover -s tests -v` (`17` testes aprovados, `OK`).
  - Execução de `.\venv\Scripts\python.exe -m compileall -q elevenclock` (saída `0`).
  - Testes diretos dos especificadores `strftime` (`%#` vs `%-`, `%W`, `%w`, `%j`, `%y`) no Python `3.11.18` no Windows.
  - Execução manual do ElevenClock (`elevenclock/__init__.py --settings`) no Windows 11 e revisão dos arquivos antes do commit (`2638370`) e merge (`9411c7b`).

---

## 3. ChatGPT

- **Ferramenta utilizada:** ChatGPT (OpenAI).
- **Objetivo:** elaboração de prompts estruturados para orientar tarefas no Antigravity, auxílio na redação e revisão textual dos arquivos `README.md` (buscando linguagem acadêmica e objetiva), esclarecimento de conceitos técnicos, apoio à análise do projeto e continuação da elaboração dos diagramas UML.
- **Principais prompts utilizados:**
  1. Solicitações de explicações sobre conceitos técnicos, funcionamento do código e arquitetura do ElevenClock.
  2. `"Gere um arquivo com os códigos dos diagramas UML para cada categoria solicitada na especificação do TP. Explique o motivo da escolha de cada diagrama e padronize todos com a paleta de cores azul-naval e verde-água, seguindo a identidade visual iniciada nos slides da apresentação."`
  3. Solicitações de elaboração e aprimoramento de prompts para orientar o Antigravity nas tarefas de análise do repositório, planejamento e implementação da correção da Issue `#1399` e organização dos arquivos do trabalho.
  4. Solicitações de revisão e aprimoramento de textos acadêmicos, especialmente dos arquivos Markdown e dos conteúdos destinados aos slides.
- **Resultados utilizados:**
  - Prompts estruturados de planejamento, implementação, investigação de bug e organização do repositório aplicados posteriormente no Antigravity.
  - Revisão de estilo e objetividade para os textos dos arquivos Markdown e slides.
  - Explicações de conceitos técnicos e auxílio na justificativa das decisões relacionadas à evolução do software.
  - Elaboração e aprimoramento dos diagramas UML posteriores, dando continuidade aos primeiros diagramas produzidos com o Claude.
- **Resultados descartados:**
  - Sugestões que não correspondiam ao funcionamento real do código, não estavam de acordo com o escopo do trabalho ou não tinham sustentação nos arquivos do projeto foram descartadas ou adaptadas.
  - Textos e explicações que precisaram de ajustes para manter a precisão técnica e a coerência com os materiais produzidos foram revisados antes de serem aproveitados.
- **Como as informações foram verificadas:**
  - Confronto das orientações e textos gerados com o enunciado oficial do TP CSI412, os slides da apresentação e os arquivos reais presentes em `C:\ws-Phyton\ElevenClock`.
  - Conferência das informações técnicas com o código-fonte, o histórico Git e os resultados dos testes automatizados.
  - Revisão dos conteúdos para garantir que as descrições correspondessem às atividades efetivamente realizadas no desenvolvimento do trabalho.