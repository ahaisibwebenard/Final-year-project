"""Context-free grammar examples and a general Earley recognizer."""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Any, Dict, Iterable, List, Sequence, Tuple


GRAMMARS: Dict[str, Dict[str, Any]] = {
    "anbn": {
        "name": "Equal a's followed by equal b's",
        "startSymbol": "S",
        "productions": {"S": [["a", "S", "b"], ["a", "b"]]},
        "alphabet": ["a", "b"],
        "description": "L = { aⁿbⁿ | n ≥ 1 }. A recursive CFG retains the a-count until matching b symbols are produced.",
        "examples": {"accept": "aaabbb", "reject": "aabbb"},
    },
    "binary-palindromes": {
        "name": "Binary palindromes",
        "startSymbol": "S",
        "productions": {"S": [["0", "S", "0"], ["1", "S", "1"], ["0"], ["1"], []]},
        "alphabet": ["0", "1"],
        "description": "The grammar adds matching symbols at both ends; ε, one-symbol strings, and longer palindromes are included.",
        "examples": {"accept": "01110", "reject": "0110"},
    },
    "balanced-parentheses": {
        "name": "Balanced parentheses",
        "startSymbol": "S",
        "productions": {"S": [["(", "S", ")", "S"], []]},
        "alphabet": ["(", ")"],
        "description": "S → (S)S | ε generates every balanced one-type parenthesis string, including the empty string.",
        "examples": {"accept": "(()())()", "reject": "(()"},
    },
    "equal-ab": {
        "name": "Equal numbers of a and b",
        "startSymbol": "S",
        "productions": {"S": [["a", "S", "b", "S"], ["b", "S", "a", "S"], []]},
        "alphabet": ["a", "b"],
        "description": "L = { w ∈ {a,b}* | countₐ(w) = countᵦ(w) }. The order may vary; only the totals must match.",
        "examples": {"accept": "abbaab", "reject": "abbaa"},
    },
    "expressions": {
        "name": "Arithmetic expressions",
        "startSymbol": "E",
        "productions": {
            "E": [["E", "+", "T"], ["T"]],
            "T": [["T", "*", "F"], ["F"]],
            "F": [["(", "E", ")"], ["i"]],
        },
        "alphabet": ["i", "+", "*", "(", ")"],
        "description": "The layered expression grammar gives * higher precedence than + and allows parentheses.",
        "examples": {"accept": "i+i*i", "reject": "i+*i"},
    },
}


def get_grammar(grammar_id: str) -> Dict[str, Any]:
    grammar = GRAMMARS.get(grammar_id)
    if grammar is None:
        raise ValueError(f"Unknown context-free grammar '{grammar_id}'.")
    return {"grammarId": grammar_id, **grammar}


def parse_with_earley(grammar_id: str, text: str) -> Dict[str, Any]:
    """Recognize a string for any finite CFG using Earley's chart algorithm.

    Grammar symbols in the included examples are single Unicode code points, so
    input is tokenized by code point. Each chart item is (lhs, rhs, dot, origin).
    """
    grammar = get_grammar(grammar_id)
    if len(text) > 256:
        raise ValueError("Grammar input is limited to 256 symbols in this teaching prototype.")
    productions: Dict[str, List[Tuple[str, ...]]] = {
        lhs: [tuple(rhs) for rhs in alternatives]
        for lhs, alternatives in grammar["productions"].items()
    }
    nonterminals = set(productions)
    input_symbols = list(text)
    if any(symbol not in grammar["alphabet"] for symbol in input_symbols):
        invalid = next(symbol for symbol in input_symbols if symbol not in grammar["alphabet"])
        raise ValueError(f"Input symbol '{invalid}' is not in this grammar's terminal alphabet.")

    augmented = "@START"
    while augmented in nonterminals:
        augmented = "_" + augmented
    productions[augmented] = [(grammar["startSymbol"],)]
    nonterminals.add(augmented)
    charts: List[set[Tuple[str, Tuple[str, ...], int, int]]] = [set() for _ in range(len(input_symbols) + 1)]
    charts[0].add((augmented, (grammar["startSymbol"],), 0, 0))

    for position in range(len(charts)):
        agenda = deque(charts[position])
        processed = set()
        while agenda:
            item = agenda.popleft()
            if item in processed:
                continue
            processed.add(item)
            lhs, rhs, dot, origin = item
            if dot < len(rhs):
                expected = rhs[dot]
                if expected in nonterminals:
                    for production in productions[expected]:
                        predicted = (expected, production, 0, position)
                        if predicted not in charts[position]:
                            charts[position].add(predicted)
                            agenda.append(predicted)
                    # A nullable production may have completed before this waiter
                    # entered the chart; advance it here as well as in completer.
                    for completed in list(charts[position]):
                        c_lhs, c_rhs, c_dot, c_origin = completed
                        if c_lhs == expected and c_origin == position and c_dot == len(c_rhs):
                            advanced = (lhs, rhs, dot + 1, origin)
                            if advanced not in charts[position]:
                                charts[position].add(advanced)
                                agenda.append(advanced)
                elif position < len(input_symbols) and input_symbols[position] == expected:
                    scanned = (lhs, rhs, dot + 1, origin)
                    if scanned not in charts[position + 1]:
                        charts[position + 1].add(scanned)
            else:
                for waiting in list(charts[origin]):
                    w_lhs, w_rhs, w_dot, w_origin = waiting
                    if w_dot < len(w_rhs) and w_rhs[w_dot] == lhs:
                        advanced = (w_lhs, w_rhs, w_dot + 1, w_origin)
                        if advanced not in charts[position]:
                            charts[position].add(advanced)
                            agenda.append(advanced)
        # All items in the next chart are processed by the next outer iteration.

    accepted = (augmented, (grammar["startSymbol"],), 1, 0) in charts[-1]

    def show(item: Tuple[str, Tuple[str, ...], int, int]) -> str:
        lhs, rhs, dot, origin = item
        body = list(rhs)
        body.insert(dot, "•")
        return f"{lhs} → {' '.join(body) if body else '•'}  [{origin}]"

    return {
        "grammarId": grammar_id,
        "input": text,
        "accepted": accepted,
        "chart": [{"position": index, "items": sorted(show(item) for item in items)} for index, items in enumerate(charts)],
        "chartSizes": [len(items) for items in charts],
        "explanation": "Earley's algorithm predicts productions, scans matching terminals, and completes recognized nonterminals. The augmented start item completes only when the entire input is derived.",
    }
