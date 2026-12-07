import datetime
import re

# Configuração de largura
ZERO_PADDED_WIDTHS: dict[str, int] = {
    "%d": 2,
    "%m": 2,
    "%y": 2,
    "%H": 2,
    "%I": 2,
    "%M": 2,
    "%S": 2,
    "%U": 2,
    "%W": 2,
    "%V": 2,
    "%j": 3,
    "%Y": 4,
    "%G": 4,
    "%f": 6,
}

_POST_EXPR_RE = re.compile(r"\d+(\s*[\+\-]\s*\d+)*")
_RAW_EXPR_RE = re.compile(
    r"^\s*(?:%#?[a-zA-Z]|\d+)(?:\s*[\+\-]\s*(?:%#?[a-zA-Z]|\d+))*\s*$"
)
_FIRST_RAW_TOKEN_RE = re.compile(r"^\s*(%#?[a-zA-Z]|\d+)")
_FIRST_FORMATTED_TOKEN_RE = re.compile(r"^\s*(\d+)")


# Lógica de processamento de expressões que foi transferida de tools.py
def evaluate_simple_expression(expression: str) -> int:
    """Evaluate an integer arithmetic expression of the form `x +/- y`."""
    tokens = re.split(r"(\+|\-)", expression)
    result = int(tokens[0].strip())

    for i in range(1, len(tokens), 2):
        operator = tokens[i].strip()
        operand = int(tokens[i + 1].strip())

        if operator == "+":
            result += operand
        elif operator == "-":
            result -= operand
    return result


# Inferência e formatação de largura para correção da issue #1399
def _infer_expression_width(raw_expr: str | None, formatted_expr: str) -> int:
    """Determine the minimum zero-padded width from the leading token."""
    if raw_expr is not None:
        raw_match = _FIRST_RAW_TOKEN_RE.match(raw_expr)
        if raw_match:
            first_raw = raw_match.group(1)
            if first_raw.startswith("%#"):
                return 0
            if first_raw.startswith("%"):
                return ZERO_PADDED_WIDTHS.get(first_raw, 0)

    fmt_match = _FIRST_FORMATTED_TOKEN_RE.match(formatted_expr)
    if fmt_match:
        first_formatted = fmt_match.group(1)
        if len(first_formatted) > 1 and first_formatted.startswith("0"):
            return len(first_formatted)
    return 0


def _format_padded_result(value: int, width: int) -> str:
    """Format an evaluated integer while preserving leading zeros when applicable."""
    if value < 0 or width <= 1:
        return str(value)
    return str(value).zfill(width)


def extract_sec_from_format(expression: str) -> list:
    """Split a `(*{sec+/-N})` expression into `[format_string, seconds_offset]`."""
    extract_sec = re.findall(r"(.*)(\{sec([+-]\d*)\})$", expression)
    result = []
    if len(extract_sec) > 0 and extract_sec[0][1] != "":
        result.append(extract_sec[0][0])
        result.append(extract_sec[0][2])
    else:
        result.append(expression)
        result.append(0)
    return result


def evaluate_expression_string(d: float, s: str, offset: float = 0) -> str:
    """Format a timestamp using `strftime` directives and `{...}` arithmetic offsets."""
    dt = datetime.datetime.fromtimestamp(d - offset)

    def evaluate_match_time(match: re.Match) -> str:
        expression = extract_sec_from_format(match.group(1))
        return str(
            datetime.datetime.fromtimestamp(d + int(expression[1])).strftime(
                expression[0]
            )
        )

    # Processamento dos offsets antes da formatação final
    def evaluate_raw_match(match: re.Match) -> str:
        raw_expr = match.group(1)
        if not _RAW_EXPR_RE.fullmatch(raw_expr):
            return match.group(0)
        formatted_expr = dt.strftime(raw_expr)
        if not _POST_EXPR_RE.fullmatch(formatted_expr):
            return match.group(0)
        width = _infer_expression_width(raw_expr, formatted_expr)
        return _format_padded_result(evaluate_simple_expression(formatted_expr), width)

    def evaluate_match(match: re.Match) -> str:
        expression = match.group(1)
        if _POST_EXPR_RE.fullmatch(expression):
            width = _infer_expression_width(None, expression)
            return _format_padded_result(evaluate_simple_expression(expression), width)
        return match.group(0)

    time_formatted = re.sub(
        r"\(([^)]*\{sec([+-]\d*)\})\)", evaluate_match_time, s
    )
    time_formatted = re.sub(r"\{([^}]*)\}", evaluate_raw_match, time_formatted)
    time_formatted = dt.strftime(time_formatted)
    time_formatted = re.sub(r"\{([^}]*)\}", evaluate_match, time_formatted)
    return time_formatted
