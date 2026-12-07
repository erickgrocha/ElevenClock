# 05 — Proposta de Evolução, MVP e Análise de Impacto

## 1. Issue Escolhida e Justificativa

- **Issue selecionada:** **#1399** (*"[BUG] Zero padding is disabled when offset is applied"*) no repositório `marticliment/ElevenClock`.
- **Relação com PR aberto no upstream:** **PR #1434** (*"Fix zero padding disappears when offset is applied"*), aberto sem revisão e sem testes automatizados.
- **Justificativa:** A issue possui rótulo `ready-to-go` no projeto original, é reproduzível diretamente nos formatos personalizados de data e hora do ElevenClock e possui um PR anterior com falhas verificáveis.

---

## 2. Análise do Problema

Ao utilizar expressões personalizadas com offsets aritméticos, como `%y{%W+1}.%w` ou `{%W-1}`:

1. No fluxo original de [`elevenclock/tools.py`](../elevenclock/tools.py), `evaluate_expression_string()` executava `datetime.datetime.fromtimestamp(d - offset).strftime(...)` **antes** de avaliar os blocos `{...}`.
2. Após o `strftime`, `{%W-1}` (na semana `10`) e `{%#W-1}` (sem zero à esquerda) transformavam-se igualmente em `"{10-1}"`.
3. Em seguida, `evaluate_simple_expression()` convertia o primeiro operando com `int(tokens[0].strip())`, descartando os zeros à esquerda.

### Limitações identificadas no PR #1434 (upstream)

O PR #1434 tentou corrigir `evaluate_simple_expression()` verificando `first_token.startswith("0")` e retornando `f"0{result}"`. Essa tentativa apresenta falhas:

| Operação | Resultado do PR #1434 | Resultado Esperado | Problema |
|---|---|---|---|
| `01 + 1` | `02` | `02` | Funciona apenas para valores que permanecem com 1 dígito |
| `09 + 1` | `010` *(incorreto)* | `10` | Acrescenta um zero desnecessário quando o resultado já tem 2 dígitos |
| `10 - 1` | `9` *(incorreto)* | `09` | Não preserva a largura original de 2 dígitos quando o primeiro operando não inicia com `0` |
| `01 - 4` | `0-3` *(incorreto)* | `-3` | Concatena `0` antes do sinal negativo |

---

## 3. Solução Proposta

Adotar uma abordagem híbrida que preserva a semântica aritmética existente (sem substituir por `datetime.timedelta`, evitando alterações indevidas de calendário/wrap-around) seguindo três passos:

1. **Identifica a largura original:** antes do `strftime` principal, inspeciona o especificador dentro de `{...}` (ex.: `%W`, `%V`, `%U`, `%H`, `%d`, `%m`, `%y` → largura `2`; `%j` → largura `3`; `%Y`, `%G` → largura `4`; `%f` → largura `6`; `%#...`, `%w`, `%u` → sem padding).
2. **Aplica o offset:** formata o trecho com `dt.strftime(raw_expr)` e executa `evaluate_simple_expression()` retornando `int`.
3. **Formata preservando os zeros à esquerda:** aplica `.zfill(width)` para resultados não negativos (e `str(value)` para negativos, evitando `0-3`).
4. **Separa a lógica de processamento:** extrai `evaluate_simple_expression()`, `evaluate_expression_string()` e `extract_sec_from_format()` de `tools.py` para o módulo independente [`elevenclock/expression_utils.py`](../elevenclock/expression_utils.py), permitindo testes automatizados sem depender de `windll`, Registro do Windows ou PySide6.

---

## 4. MVP (Produto Mínimo Viável)

Conforme definido na apresentação (Slide 24):

- **O que será feito:**
  - Correção do processamento de offsets em expressões personalizadas, preservando a largura original dos valores numéricos.
  - Extração da lógica pura para `elevenclock/expression_utils.py`, mantendo reexportação em `elevenclock/tools.py`.
  - Criação da suíte de testes automatizados em `tests/test_expressions.py`.
- **Valor entregue:**
  - Formatação correta dos resultados, evitando perda (`10 - 1 -> 09`) ou adição indevida (`09 + 1 -> 010`) de zeros à esquerda.
  - Primeira suíte de testes automatizados para a lógica de formatação de expressões do projeto.
- **Fora do escopo:**
  - Alterações na interface gráfica.
  - Novas opções de personalização na tela de configurações.
- **Justificativa:** intervenção enxuta, segura e verificável que resolve diretamente a issue `#1399` sem risco de regressão visual ou quebra de compatibilidade nos formatos já existentes.

---

## 5. Análise de Impacto

| Área | Artefatos Afetados | Impacto |
|---|---|---|
| **Módulos** | [`elevenclock/expression_utils.py`](../elevenclock/expression_utils.py) *(novo)* e [`elevenclock/tools.py`](../elevenclock/tools.py) | Extração das funções de expressão e reexportação em `tools.py`; chamadores existentes não precisam mudar |
| **Chamadores na UI / Relógio** | [`elevenclock/__init__.py`](../elevenclock/__init__.py#L1325) e [`elevenclock/settings.py`](../elevenclock/settings.py#L3161) | Herdam automaticamente a correção via `tools.py`, tanto no relógio da barra quanto na prévia das configurações |
| **Testes** | [`tests/test_expressions.py`](../tests/test_expressions.py) *(novo)* | Adiciona 17 testes automatizados com `unittest`, executáveis de forma isolada |
| **Interface Gráfica / Banco de Dados** | — | Sem impacto; o projeto não usa banco de dados e nenhuma tela foi alterada |
| **Empacotamento** | [`build.cmd`](../build.cmd), [`elevenclock/elevenclock.spec`](../elevenclock/elevenclock.spec) | Sem impacto estrutural; o PyInstaller resolve `from expression_utils import ...` a partir de `tools.py` |
