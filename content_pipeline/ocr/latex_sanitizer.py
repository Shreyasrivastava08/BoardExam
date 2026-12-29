"""Sanitize OCR-extracted math text while preserving LaTeX commands and symbols."""

from __future__ import annotations

import re

_PRESERVED_COMMANDS = (
    "frac", "sqrt", "int", "sum", "prod", "lim", "rightarrow", "leftarrow",
    "Rightarrow", "to", "cdot", "times", "div", "pm", "mp", "leq", "geq", "neq",
    "approx", "equiv", "infty", "partial", "nabla", "vec", "hat", "bar",
    "alpha", "beta", "gamma", "delta", "epsilon", "varepsilon", "theta",
    "lambda", "mu", "nu", "pi", "rho", "sigma", "tau", "phi", "varphi",
    "psi", "omega", "Delta", "Omega", "Sigma", "Phi", "Theta", "Lambda",
)
_CMD_PATTERN = r"\\(?:" + "|".join(_PRESERVED_COMMANDS) + r")(?![A-Za-z])"
_MATH_TOKEN_RE = re.compile(
    rf"(?:{_CMD_PATTERN}|[A-Za-z0-9_^{{}}\s+\-*/=.,()\[\]]+)"
)
_STRAY_DOUBLE_BS_RE = re.compile(
    r"\\\\(" + "|".join(_PRESERVED_COMMANDS) + r")(?![A-Za-z])"
)
_UNWRAPPED_CMD_RE = re.compile(
    rf"(?<!\$)({_CMD_PATTERN}(?:\s*\{{[^{{}}]*\}})*)(?!\$)"
)
_DISPLAY_DOLLAR_RE = re.compile(r"\$\$(.*?)\$\$", flags=re.DOTALL)


def _balance_inline_dollars(text: str) -> str:
    """Repair unmatched single `$` delimiters on a per-line basis."""
    repaired_lines: list[str] = []
    for line in text.splitlines():
        # Count unescaped single '$' (ignore '$$' placeholders)
        protected = line.replace("$$", "\x00DISP\x00")
        count = len(re.findall(r"(?<!\\)\$", protected))
        if count % 2 == 1:
            # Close an unclosed math span at line end when a LaTeX cue exists
            last_idx = protected.rfind("$")
            trailing = protected[last_idx + 1 :]
            if re.search(r"\\[A-Za-z]+|[\^_]", trailing):
                protected = protected + "$"
            else:
                # Stray trailing '$' with no math content: remove it
                protected = protected[:last_idx] + trailing
        # Collapse extra spaces immediately inside inline delimiters: "$ x $" -> "$x$"
        protected = re.sub(
            r"(?<!\\)\$\s+([^$]+?)\s+(?<!\\)\$",
            r"$\1$",
            protected,
        )
        repaired_lines.append(protected.replace("\x00DISP\x00", "$$"))
    return "\n".join(repaired_lines)


def _close_unmatched_braces(text: str) -> str:
    """Balance `{` and `}` inside inline `$...$` spans."""
    def _fix_span(match: re.Match[str]) -> str:
        inner = match.group(1)
        depth = inner.count("{") - inner.count("}")
        if depth > 0:
            inner = inner + ("}" * depth)
        elif depth < 0:
            inner = ("{" * (-depth)) + inner
        return f"${inner}$"

    return re.sub(r"(?<!\$)\$(?!\$)([^$]+?)(?<!\$)\$(?!\$)", _fix_span, text)


def _fix_display_delimiters(text: str) -> str:
    """Ensure `$$` display math delimiters are balanced."""
    count = text.count("$$")
    if count % 2 == 1:
        text = text + "$$"
    return _DISPLAY_DOLLAR_RE.sub(lambda m: f"$${m.group(1).strip()}$$", text)


def sanitize_latex(raw_text: str) -> str:
    """Clean OCR artifacts and repair broken LaTeX math delimiters.

    Preserves standard math commands (\\frac, \\sqrt, \\int, \\sum, Greek
    letters, \\rightarrow, superscripts, and subscripts).
    """
    if not raw_text:
        return ""
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    # Undo OCR/JSON double-escaped commands like \\frac -> \frac
    text = _STRAY_DOUBLE_BS_RE.sub(r"\\\1", text)
    # Normalize spaced superscripts/subscripts like "x ^ 2" -> "x^2"
    text = re.sub(r"\s*([\^_])\s*", r"\1", text)
    # Normalize broken command spacing like "\ frac" -> "\frac"
    text = re.sub(
        r"\\\s+(" + "|".join(_PRESERVED_COMMANDS) + r")(?![A-Za-z])",
        r"\\\1",
        text,
    )
    text = _fix_display_delimiters(text)
    text = _balance_inline_dollars(text)
    text = _close_unmatched_braces(text)
    return text.strip()
