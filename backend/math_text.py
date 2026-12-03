"""Maths in model-written quiz text, made readable without a maths renderer.

The model writes maths as LaTeX: "\\frac{3}{4}", "x^2", "\\times". The quiz page
shows plain text, so LaTeX reached learners as markup, and worse: before
`backend.llm._extract_json` protected the backslashes, "\\frac" was read as a JSON form feed
followed by "rac", and a participant saw "( rac{3}{4} + rac{2}{5} )".

`plain_math` turns the common school-level forms into text a reader expects
(3/4, x², ×, √, ≤) and drops the LaTeX delimiters. Anything it does not
recognise is left as written. Options and the answer go through the same
function, so the answer still matches its option exactly.
"""

import re

_SUPERSCRIPTS = str.maketrans("0123456789+-=()ni", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ")
_SUBSCRIPTS = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
_SUPERSCRIPTABLE = set("0123456789+-=()ni")

# Escapes JSON made from the first letter of a LaTeX command, put back: the
# letter itself became the control character, so "\frac" survives only as a
# form feed followed by "rac". Text stored before the parser was fixed still
# carries them.
_MANGLED = [
    (re.compile("\x0c(?=rac)"), "\\\\f"),
    (re.compile("\x08(?=eta|inom)"), "\\\\b"),
    (re.compile("\t(?=imes|ext|heta|frac|o(?![A-Za-z]))"), "\\\\t"),
    (re.compile("\r(?=ight)"), "\\\\r"),
]

_SYMBOLS = [
    (r"\\left\b|\\right\b", ""),
    (r"\\times", "×"), (r"\\div", "÷"), (r"\\cdot", "·"), (r"\\pm", "±"),
    (r"\\leq?", "≤"), (r"\\geq?", "≥"), (r"\\neq", "≠"), (r"\\approx", "≈"),
    (r"\\pi", "π"), (r"\\theta", "θ"), (r"\\alpha", "α"), (r"\\beta", "β"),
    (r"\\infty", "∞"), (r"\\(?:rightarrow|to)", "→"),
    (r"\^\s*\\circ|\\circ", "°"), (r"\\(?:cdots|ldots|dots)", "…"),
    (r"\\log", "log"), (r"\\ln", "ln"), (r"\\quad", " "),
]
_SYMBOL_PATTERNS = [(re.compile(pattern + r"(?![A-Za-z])"), out) for pattern, out in _SYMBOLS]

_FRACTION = re.compile(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}")
_SQRT = re.compile(r"\\sqrt\s*\{([^{}]*)\}")
_TEXT = re.compile(r"\\(?:text|mathrm|mathbf|operatorname)\s*\{([^{}]*)\}")
_BRACED_POWER = re.compile(r"\^\{([^{}]*)\}")
_POWER = re.compile(r"\^(\d+|[ni](?![A-Za-z]))")
_BRACED_INDEX = re.compile(r"_\{(\d+)\}")
_LOG_BASE = re.compile(r"\blog_(\d+)")
_DOLLAR_MATH = re.compile(r"\$([^$]*[\\^{}][^$]*)\$")
_DELIMITERS = re.compile(r"\\[()\[\]]|\$\$")
_ESCAPED_CHAR = re.compile(r"\\([%$&#_{}])")
_SPACING = re.compile(r"\\[,;:! ]")


def _grouped(part):
    """Wrap a fraction's part in brackets when it is more than one term."""
    part = part.strip()
    return f"({part})" if re.search(r"[\s+\-×÷*/·]", part) else part


def _superscript(match):
    body = match.group(1)
    if body and set(body) <= _SUPERSCRIPTABLE:
        return body.translate(_SUPERSCRIPTS)
    return f"^({body})" if len(body) > 1 else f"^{body}"


def plain_math(text):
    """Readable text for LaTeX-style maths; anything else is returned unchanged."""
    if not isinstance(text, str) or not text:
        return text
    for pattern, replacement in _MANGLED:
        text = pattern.sub(replacement, text)
    if "\\" not in text and "^" not in text and "$" not in text and "_{" not in text:
        return text

    text = _DOLLAR_MATH.sub(lambda m: m.group(1), text)
    text = _DELIMITERS.sub("", text)
    text = _TEXT.sub(lambda m: m.group(1), text)
    previous = None
    while previous != text:  # innermost first, so nested fractions resolve
        previous = text
        text = _FRACTION.sub(lambda m: f"{_grouped(m.group(1))}/{_grouped(m.group(2))}", text)
        text = _SQRT.sub(lambda m: "√" + _grouped(m.group(1)), text)
    for pattern, replacement in _SYMBOL_PATTERNS:
        text = pattern.sub(replacement, text)
    text = _BRACED_POWER.sub(_superscript, text)
    text = _POWER.sub(_superscript, text)
    text = _BRACED_INDEX.sub(lambda m: m.group(1).translate(_SUBSCRIPTS), text)
    text = _LOG_BASE.sub(lambda m: "log" + m.group(1).translate(_SUBSCRIPTS), text)
    text = _ESCAPED_CHAR.sub(lambda m: m.group(1), text)
    text = _SPACING.sub(" ", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    # Removing "\(" and "\)" leaves the spaces that sat inside them.
    text = re.sub(r"\( +", "(", re.sub(r" +([?.,!)])", r"\1", text))
    return text.strip()
