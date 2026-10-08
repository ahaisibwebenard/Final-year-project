"""Exact operations and small regular-expression compiler for finite automata."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Sequence, Set, Tuple

from backend.app.automata.engine import validate_automaton

EPSILON = "ε"
EMPTY_LANGUAGE = "∅"


def _check_dfa(machine: Dict[str, Any]) -> Tuple[List[str], List[str], List[Dict[str, str]], str, Set[str]]:
    states = list(dict.fromkeys(machine.get("states", [])))
    alphabet = list(dict.fromkeys(machine.get("alphabet", [])))
    transitions = list(machine.get("transitions", []))
    initial = machine.get("initialState")
    accepting = set(machine.get("acceptingStates", []))
    if not states or not alphabet:
        raise ValueError("A DFA must define at least one state and one input symbol.")
    errors = validate_automaton(states, alphabet, transitions, initial, accepting)
    if errors:
        raise ValueError("; ".join(errors))
    seen: Set[Tuple[str, str]] = set()
    for transition in transitions:
        key = (transition["from"], transition["symbol"])
        if key in seen:
            raise ValueError(f"DFA is nondeterministic: more than one transition leaves {key[0]} on {key[1]}.")
        seen.add(key)
        if transition["symbol"] in {EPSILON, "epsilon", "eps", ""}:
            raise ValueError("A DFA cannot contain epsilon transitions.")
    return states, alphabet, transitions, initial, accepting


def complete_dfa(machine: Dict[str, Any]) -> Dict[str, Any]:
    """Add one trap state exactly when a state/symbol transition is missing."""
    states, alphabet, transitions, initial, accepting = _check_dfa(machine)
    mapping = {(t["from"], t["symbol"]): t["to"] for t in transitions}
    missing = [(state, symbol) for state in states for symbol in alphabet if (state, symbol) not in mapping]
    result_transitions = [dict(t) for t in transitions]
    result_states = list(states)
    sink = None
    if missing:
        sink = "trap"
        while sink in result_states:
            sink = f"_{sink}"
        result_states.append(sink)
        for state, symbol in missing:
            result_transitions.append({"from": state, "symbol": symbol, "to": sink})
        result_transitions.extend({"from": sink, "symbol": symbol, "to": sink} for symbol in alphabet)
    return {
        "states": result_states,
        "alphabet": alphabet,
        "transitions": result_transitions,
        "initialState": initial,
        "acceptingStates": [state for state in result_states if state in accepting],
        "addedTrapState": sink,
        "complete": True,
    }


def complement_dfa(machine: Dict[str, Any]) -> Dict[str, Any]:
    """Complement a language over the same alphabet after making its DFA total."""
    completed = complete_dfa(machine)
    accepting = set(completed["acceptingStates"])
    completed["acceptingStates"] = [state for state in completed["states"] if state not in accepting]
    completed["operation"] = "complement"
    completed["explanation"] = "The complete DFA keeps every transition and swaps accepting with non-accepting states."
    return completed


def _reachable(machine: Dict[str, Any]) -> List[str]:
    outgoing: Dict[str, Dict[str, str]] = {}
    for transition in machine["transitions"]:
        outgoing.setdefault(transition["from"], {})[transition["symbol"]] = transition["to"]
    seen = {machine["initialState"]}
    ordered = [machine["initialState"]]
    queue = deque(ordered)
    while queue:
        state = queue.popleft()
        for symbol in machine["alphabet"]:
            target = outgoing[state][symbol]
            if target not in seen:
                seen.add(target)
                ordered.append(target)
                queue.append(target)
    return ordered


def minimize_dfa(machine: Dict[str, Any]) -> Dict[str, Any]:
    """Minimize a DFA by reachable-state partition refinement (Hopcroft-style)."""
    completed = complete_dfa(machine)
    states = _reachable(completed)
    alphabet = completed["alphabet"]
    accepting = set(completed["acceptingStates"]) & set(states)
    transitions = {(t["from"], t["symbol"]): t["to"] for t in completed["transitions"]}
    partitions = [part for part in (accepting, set(states) - accepting) if part]
    history: List[List[List[str]]] = [[sorted(part) for part in partitions]]

    while True:
        block_of = {state: index for index, block in enumerate(partitions) for state in block}
        refined: List[Set[str]] = []
        changed = False
        for block in partitions:
            groups: Dict[Tuple[int, ...], Set[str]] = {}
            for state in states:
                if state not in block:
                    continue
                signature = tuple(block_of[transitions[(state, symbol)]] for symbol in alphabet)
                groups.setdefault(signature, set()).add(state)
            refined.extend(groups.values())
            changed |= len(groups) > 1
        partitions = refined
        history.append([sorted(part) for part in partitions])
        if not changed:
            break

    partitions.sort(key=lambda part: min(states.index(state) for state in part))
    names = {state: f"M{index}" for index, part in enumerate(partitions) for state in part}
    minimized_transitions = []
    for index, part in enumerate(partitions):
        representative = next(state for state in states if state in part)
        for symbol in alphabet:
            minimized_transitions.append({"from": f"M{index}", "symbol": symbol, "to": names[transitions[(representative, symbol)]]})
    minimized_states = [f"M{index}" for index in range(len(partitions))]
    minimized_accepting = [names[state] for state in states if state in accepting]
    minimized_accepting = list(dict.fromkeys(minimized_accepting))
    return {
        "states": minimized_states,
        "alphabet": alphabet,
        "transitions": minimized_transitions,
        "initialState": names[completed["initialState"]],
        "acceptingStates": minimized_accepting,
        "equivalenceClasses": [sorted(part) for part in partitions],
        "partitionTrace": history,
        "removedUnreachableStates": [state for state in completed["states"] if state not in states],
        "addedTrapState": completed["addedTrapState"],
        "operation": "minimize",
        "explanation": "Only reachable states remain; partition refinement groups states with identical future acceptance behavior.",
    }


def _pair_product(left: Dict[str, Any], right: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[Tuple[str, str], str]]:
    left = complete_dfa(left)
    right = complete_dfa(right)
    if set(left["alphabet"]) != set(right["alphabet"]):
        raise ValueError("Both DFAs must use the same alphabet to compare or combine their languages.")
    alphabet = left["alphabet"]
    lmap = {(t["from"], t["symbol"]): t["to"] for t in left["transitions"]}
    rmap = {(t["from"], t["symbol"]): t["to"] for t in right["transitions"]}
    start = (left["initialState"], right["initialState"])
    pairs = [start]
    names = {start: "P0"}
    queue = deque([start])
    transitions: List[Dict[str, str]] = []
    while queue:
        a, b = queue.popleft()
        for symbol in alphabet:
            target = (lmap[(a, symbol)], rmap[(b, symbol)])
            if target not in names:
                names[target] = f"P{len(names)}"
                pairs.append(target)
                queue.append(target)
            transitions.append({"from": names[(a, b)], "symbol": symbol, "to": names[target]})
    return ({"states": [names[pair] for pair in pairs], "alphabet": alphabet, "transitions": transitions, "initialState": "P0"}, names)


def compare_dfas(left: Dict[str, Any], right: Dict[str, Any]) -> Dict[str, Any]:
    """Return DFA equivalence and the shortest distinguishing string, if any."""
    product, names = _pair_product(left, right)
    laccept = set(left.get("acceptingStates", []))
    raccept = set(right.get("acceptingStates", []))
    left_total = complete_dfa(left)
    right_total = complete_dfa(right)
    laccept = set(left_total["acceptingStates"])
    raccept = set(right_total["acceptingStates"])
    transitions = {(t["from"], t["symbol"]): t["to"] for t in product["transitions"]}
    pair_by_name = {name: pair for pair, name in names.items()}
    queue = deque([(product["initialState"], "")])
    visited = {product["initialState"]}
    trace = []
    while queue:
        state, word = queue.popleft()
        a, b = pair_by_name[state]
        mismatch = (a in laccept) != (b in raccept)
        trace.append({"pair": [a, b], "prefix": word, "leftAccepts": a in laccept, "rightAccepts": b in raccept})
        if mismatch:
            return {"equivalent": False, "counterexample": word, "leftAccepts": a in laccept, "rightAccepts": b in raccept, "productTrace": trace, "explanation": "The shortest counterexample reaches a product state where exactly one DFA is accepting."}
        for symbol in product["alphabet"]:
            target = transitions[(state, symbol)]
            if target not in visited:
                visited.add(target)
                queue.append((target, word + symbol))
    return {"equivalent": True, "counterexample": None, "leftAccepts": None, "rightAccepts": None, "productTrace": trace, "explanation": "Every reachable product state agrees on acceptance, so the DFAs recognize the same language."}


def product_dfa(left: Dict[str, Any], right: Dict[str, Any], operation: str) -> Dict[str, Any]:
    """Construct a reachable DFA for union, intersection, or difference."""
    if operation not in {"union", "intersection", "difference"}:
        raise ValueError("Operation must be union, intersection, or difference.")
    product, names = _pair_product(left, right)
    left_accept = set(complete_dfa(left)["acceptingStates"])
    right_accept = set(complete_dfa(right)["acceptingStates"])
    pairs = {name: pair for pair, name in names.items()}
    accepted: List[str] = []
    for name, (a, b) in pairs.items():
        a_yes, b_yes = a in left_accept, b in right_accept
        if (operation == "union" and (a_yes or b_yes)) or (operation == "intersection" and a_yes and b_yes) or (operation == "difference" and a_yes and not b_yes):
            accepted.append(name)
    product.update({"acceptingStates": accepted, "operation": operation, "componentStates": {name: list(pair) for name, pair in pairs.items()}})
    return product


@dataclass(frozen=True)
class Fragment:
    start: str
    end: str


class _RegexParser:
    def __init__(self, source: str) -> None:
        if len(source) > 256:
            raise ValueError("Regular expressions are limited to 256 characters in this prototype.")
        self.tokens: List[Tuple[str, bool]] = []
        escaped = False
        for char in source:
            if escaped:
                self.tokens.append((char, True))
                escaped = False
            elif char == "\\":
                escaped = True
            elif char.isspace():
                continue
            else:
                self.tokens.append((char, False))
        if escaped:
            raise ValueError("A regular expression cannot end with an unfinished escape.")
        self.index = 0

    def parse(self) -> Any:
        if not self.tokens:
            return ("epsilon",)
        expression = self._union()
        if self.index != len(self.tokens):
            raise ValueError(f"Unexpected token '{self.tokens[self.index][0]}'.")
        return expression

    def _union(self) -> Any:
        if self._peek("|"):
            raise ValueError("Every union alternative needs an expression; write ε for the empty string.")
        choices = [self._concat()]
        while self._peek("|"):
            self.index += 1
            if self.index >= len(self.tokens) or self._peek(")") or self._peek("|"):
                raise ValueError("Every union alternative needs an expression; write ε for the empty string.")
            choices.append(self._concat())
        return choices[0] if len(choices) == 1 else ("union", choices)

    def _concat(self) -> Any:
        parts = []
        while self.index < len(self.tokens) and not self._peek(")") and not self._peek("|"):
            parts.append(self._repeat())
        if not parts:
            return ("epsilon",)
        return parts[0] if len(parts) == 1 else ("concat", parts)

    def _repeat(self) -> Any:
        node = self._atom()
        while self.index < len(self.tokens) and not self.tokens[self.index][1] and self.tokens[self.index][0] in {"*", "+", "?"}:
            operator = self.tokens[self.index][0]
            self.index += 1
            node = ("repeat", operator, node)
        return node

    def _atom(self) -> Any:
        if self.index >= len(self.tokens):
            raise ValueError("Expected a symbol or parenthesized expression.")
        char, escaped = self.tokens[self.index]
        self.index += 1
        if not escaped and char == "(":
            node = self._union()
            if not self._peek(")"):
                raise ValueError("Unmatched opening parenthesis in regular expression.")
            self.index += 1
            return node
        if not escaped and char == ")":
            raise ValueError("Unmatched closing parenthesis in regular expression.")
        if not escaped and char in {"|", "*", "+", "?"}:
            raise ValueError(f"Operator '{char}' has no left-hand expression.")
        if not escaped and char == EPSILON:
            return ("epsilon",)
        if not escaped and char == EMPTY_LANGUAGE:
            return ("empty",)
        if escaped and char == EPSILON:
            raise ValueError("ε is reserved for the empty string; escape a different symbol or choose another notation.")
        return ("symbol", char)

    def _peek(self, char: str) -> bool:
        return self.index < len(self.tokens) and not self.tokens[self.index][1] and self.tokens[self.index][0] == char


def compile_regular_expression(source: str) -> Dict[str, Any]:
    """Compile union, concatenation, Kleene star, +, ?, ε and ∅ by Thompson construction."""
    ast = _RegexParser(source).parse()
    states: List[str] = []
    transitions: List[Dict[str, str]] = []
    alphabet: Set[str] = set()

    def new_state() -> str:
        if len(states) >= 1200:
            raise ValueError("This expression expands beyond the 1,200-state teaching limit.")
        state = f"r{len(states)}"
        states.append(state)
        return state

    def build(node: Any) -> Fragment:
        kind = node[0]
        if kind == "symbol":
            start, end = new_state(), new_state()
            symbol = node[1]
            alphabet.add(symbol)
            transitions.append({"from": start, "symbol": symbol, "to": end})
            return Fragment(start, end)
        if kind in {"epsilon", "empty"}:
            start, end = new_state(), new_state()
            if kind == "epsilon":
                transitions.append({"from": start, "symbol": EPSILON, "to": end})
            return Fragment(start, end)
        if kind == "concat":
            fragments = [build(part) for part in node[1]]
            for left, right in zip(fragments, fragments[1:]):
                transitions.append({"from": left.end, "symbol": EPSILON, "to": right.start})
            return Fragment(fragments[0].start, fragments[-1].end)
        if kind == "union":
            start, end = new_state(), new_state()
            for choice in node[1]:
                fragment = build(choice)
                transitions.extend([
                    {"from": start, "symbol": EPSILON, "to": fragment.start},
                    {"from": fragment.end, "symbol": EPSILON, "to": end},
                ])
            return Fragment(start, end)
        if kind == "repeat":
            operator, child = node[1], node[2]
            if operator == "+":
                return build(("concat", [child, ("repeat", "*", child)]))
            start, end = new_state(), new_state()
            fragment = build(child)
            transitions.append({"from": start, "symbol": EPSILON, "to": fragment.start})
            transitions.append({"from": fragment.end, "symbol": EPSILON, "to": end})
            if operator == "*":
                transitions.append({"from": start, "symbol": EPSILON, "to": end})
                transitions.append({"from": fragment.end, "symbol": EPSILON, "to": fragment.start})
            else:
                transitions.append({"from": start, "symbol": EPSILON, "to": end})
            return Fragment(start, end)
        raise ValueError("Unsupported regular-expression expression tree.")

    fragment = build(ast)
    return {
        "states": states,
        "alphabet": sorted(alphabet),
        "transitions": transitions,
        "initialState": fragment.start,
        "acceptingStates": [fragment.end],
        "nondeterministic": True,
        "sourceExpression": source,
        "construction": "Thompson construction",
        "operatorPrecedence": ["postfix (*, +, ?) ", "concatenation", "union (|)"],
    }
