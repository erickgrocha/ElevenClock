# 06 — Implementação, Testes e Evidências

## 1. Controle de Versão da Intervenção

- **Branch da implementação:** `correcao-issue-1399`
- **Commit principal da correção:** `2638370` (*"Finaliza a correção da issue"*, em 06/12/2026)
- **Integração na `main` do fork:** `9411c7b` (*"Merge pull request #1 from erickgrocha/correcao-issue-1399"*)

> *Observação para verificação final:* o item 7 do enunciado prevê revisão registrada no Pull Request quando o trabalho é realizado em dupla. Caso seja necessária alguma anotação adicional sobre revisão no PR `#1`, registrar ou complementar conforme o formato da entrega.

---

## 2. Alterações Realizadas no Código

### 2.1 Novo módulo: [`elevenclock/expression_utils.py`](../elevenclock/expression_utils.py)
Contém toda a lógica pura de avaliação de expressões de data/hora (123 linhas, sem dependências de PySide6 ou APIs do Windows):

- `ZERO_PADDED_WIDTHS`: mapeia especificadores `strftime` com largura fixa com zero à esquerda no Windows (`%d`, `%m`, `%y`, `%H`, `%I`, `%M`, `%S`, `%U`, `%W`, `%V` → `2`; `%j` → `3`; `%Y`, `%G` → `4`; `%f` → `6`).
- `evaluate_simple_expression(expression: str) -> int`: mantém o retorno inteiro puro para expressões `x +/- y` com uma ou mais operações.
- `_infer_expression_width(raw_expr, formatted_expr) -> int`: identifica a largura esperada a partir do primeiro especificador bruto (`%#...` → `0`, códigos em `ZERO_PADDED_WIDTHS` → `2/3/4/6`, literais com zero inicial de 2+ dígitos → `len(first_formatted)`).
- `_format_padded_result(value: int, width: int) -> str`: preserva zeros à esquerda com `.zfill(width)` para valores não negativos e retorna `str(value)` para negativos (evitando `0-3`).
- `extract_sec_from_format(expression: str)`: preserva o tratamento de blocos `(*{sec+/-N})`.
- `evaluate_expression_string(d, s, offset=0)`:
  1. Resolve blocos `(*{sec+/-N})`.
  2. Pré-avalia expressões aritméticas `{...}` preservando a largura do especificador antes do `strftime` principal.
  3. Executa `dt.strftime(...)` no restante da string.
  4. Executa fallback pós-`strftime` para compatibilidade.

### 2.2 Integração em [`elevenclock/tools.py`](../elevenclock/tools.py#L153-L158)
- As três funções anteriormente inline foram substituídas por importação e reexportação de `expression_utils`:
  - `evaluate_simple_expression`
  - `evaluate_expression_string`
  - `extract_sec_from_format`
- Com isso, os dois pontos de consumo no aplicativo — `Clock.updateTextLoop()` ([`elevenclock/__init__.py`](../elevenclock/__init__.py#L1325)) e `QSettingsLineEditCheckBox.updateText()` ([`elevenclock/settings.py`](../elevenclock/settings.py#L3161)) — passaram a utilizar a nova lógica sem alteração nos chamadores.

---

## 3. Testes Automatizados ([`tests/test_expressions.py`](../tests/test_expressions.py))

Foram implementados **17 testes automatizados** utilizando `unittest` (biblioteca padrão do Python):

- **Aritmética básica e múltiplas operações (`TestEvaluateSimpleExpression`):**
  - Soma/subtração simples e múltiplas operações da esquerda para a direita.
- **Correção da Issue #1399 (`TestIssue1399WeekAndZeroPaddingOffsets`):**
  - Transições de 2 para 1 dígito (`{%W-1}` em semana 10 → `"09"`, `{%W-9}` → `"01"`, `{%W-10}` → `"00"`).
  - Transições de 1 para 2 dígitos (`{%W+1}` em semana 09 → `"10"`, sem `"010"`).
  - Semanas `%W` (`00`), `%U` e `%V` (ISO 8601).
  - Especificadores de 3 e 4 dígitos (`%j`: `100-1 -> "099"`, `009+1 -> "010"`; `%Y`: `2025+1 -> "2026"`).
  - Demais especificadores de 2 dígitos (`%H`, `%I`, `%M`, `%S`, `%d`, `%m`, `%y`).
  - Especificadores sem zero-padding mantidos sem zero à esquerda (`%#W`, `%#H`, `%#d`, `%w`, `%u`).
  - Múltiplas operações (`{%W+2-1}`, `{%W-3+2}`).
  - Literais numéricos (`{10-1} -> "9"`, `{08+1} -> "09"`, `{09+1} -> "10"`) e resultados negativos (`{%W-4}` → `"-3"`).
- **Recursos especiais e erros (`TestSecHairsecOffsetAndErrors`):**
  - Blocos `({%H:%M {sec+3600}})` combinados com `offset` (Internet Time).
  - Preservação do marcador `hairsec`.
  - Textos em chaves sem aritmética (`{abc}`, `{foo %H}`) e propagação de `ValueError` para especificadores inválidos no Windows (`{%Q+1}`, `{%-W+1}`).
- **Regressão para formatos complexos sem offsets (`TestComplexCustomFormatsRegressionWithoutOffsets`):**
  - Tags HTML/CSS multilinha (`<p style="line-height:0.9">`, `<span style="color: red">`).
  - Porcentagens escapadas (`%%`) e chaves literais.
  - Formatos mistos com `{sec+3600}` e HTML sem offsets aritméticos.
  - Combinação de especificadores sem padding (`%#H`, `%#d`, `%#j`) e texto.

### Resultado real da execução dos testes
Executado no ambiente virtual Python `3.11.18`:

```text
.\venv\Scripts\python.exe -m unittest discover -s tests -v
Ran 17 tests in 0.004s

OK
```

Verificação adicional de compilação de bytecode:

```text
.\venv\Scripts\python.exe -m compileall -q elevenclock
(código de saída 0)
```

---

## 4. Validação Manual no Windows 11

- O aplicativo **ElevenClock 4.4.1.1** (`v4.411`) foi executado diretamente a partir do código-fonte no Windows 11 com Python `3.11.18` e `PySide6 6.6.0`:
  `.\venv\Scripts\python.exe C:\ws-Phyton\ElevenClock\elevenclock\__init__.py --settings`
- O log de execução confirmou inicialização completa do relógio (`Loaded clocks`, `Loaded everything`) sem exceções.
- Durante o teste manual com `{%w+9}` (executado em domingo `06/12/2026`, quando `%w` = `"0"`), observou-se a exibição `"9"`, o que levou à verificação na implementação: `%w` (minúsculo) representa o dia da semana (`0`–`6`, 1 dígito, sem zero à esquerda), ao passo que `%W` (maiúsculo) e demais especificadores de 2 dígitos (`%d`, `%m`, `%H`) mantêm os 2 dígitos com zero à esquerda (ex.: `{%W-39}`, `{%d+3}`, `{%m-3}` → `"09"`).

*(Espaço opcional: caso queira anexar capturas de tela da execução manual na janela de Configurações / barra de tarefas, adicione as imagens nesta pasta `06-implementacao/` e referencie-as aqui.)*
