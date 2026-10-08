"""Automata execution engine for DFA and NFA simulations."""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Set, Tuple


def build_pattern_automaton(pattern: str) -> Dict[str, Any]:
    """Build a precisely specified DFA/NFA teaching example over a finite alphabet."""
    common = {"alphabet": ["0", "1"], "initialState": "q0"}
    if pattern == "starts":
        return {**common, "states": ["q0", "q1", "q2", "dead"], "acceptingStates": ["q2"], "transitions": [
            {"from": "q0", "symbol": "0", "to": "q1"}, {"from": "q0", "symbol": "1", "to": "dead"},
            {"from": "q1", "symbol": "0", "to": "dead"}, {"from": "q1", "symbol": "1", "to": "q2"},
            {"from": "q2", "symbol": "0", "to": "q2"}, {"from": "q2", "symbol": "1", "to": "q2"},
            {"from": "dead", "symbol": "0", "to": "dead"}, {"from": "dead", "symbol": "1", "to": "dead"},
        ]}
    if pattern in {"contains", "nfa-contains"}:
        transitions = [
            {"from": "q0", "symbol": "0", "to": "q1"}, {"from": "q0", "symbol": "1", "to": "q0"},
            {"from": "q1", "symbol": "0", "to": "q1"}, {"from": "q1", "symbol": "1", "to": "q2"},
            {"from": "q2", "symbol": "0", "to": "q2"}, {"from": "q2", "symbol": "1", "to": "q2"},
        ] if pattern == "contains" else [
            {"from": "q0", "symbol": "0", "to": "q0"}, {"from": "q0", "symbol": "1", "to": "q0"},
            {"from": "q0", "symbol": "0", "to": "q1"}, {"from": "q1", "symbol": "1", "to": "q2"},
            {"from": "q2", "symbol": "0", "to": "q2"}, {"from": "q2", "symbol": "1", "to": "q2"},
        ]
        return {**common, "states": ["q0", "q1", "q2"], "acceptingStates": ["q2"], "transitions": transitions, "nondeterministic": pattern == "nfa-contains"}
    if pattern == "epsilon":
        return {**common, "states": ["q0", "q1", "q2", "q3"], "acceptingStates": ["q3"], "transitions": [
            {"from": "q0", "symbol": "0", "to": "q0"}, {"from": "q0", "symbol": "1", "to": "q0"},
            {"from": "q0", "symbol": "ε", "to": "q1"}, {"from": "q1", "symbol": "0", "to": "q2"},
            {"from": "q2", "symbol": "1", "to": "q3"}, {"from": "q3", "symbol": "0", "to": "q3"},
            {"from": "q3", "symbol": "1", "to": "q3"},
        ], "nondeterministic": True}
    if pattern == "ends":
        return {**common, "states": ["q0", "q1", "q2"], "acceptingStates": ["q2"], "transitions": [
            {"from": "q0", "symbol": "0", "to": "q1"}, {"from": "q0", "symbol": "1", "to": "q0"},
            {"from": "q1", "symbol": "0", "to": "q1"}, {"from": "q1", "symbol": "1", "to": "q2"},
            {"from": "q2", "symbol": "0", "to": "q1"}, {"from": "q2", "symbol": "1", "to": "q0"},
        ]}
    if pattern in {"even-ones", "odd-ones"}:
        return {**common, "states": ["even", "odd"], "acceptingStates": ["even" if pattern == "even-ones" else "odd"], "description": "Zeros preserve the parity of the number of ones; reading a one switches parity.", "transitions": [
            {"from": "even", "symbol": "0", "to": "even"}, {"from": "even", "symbol": "1", "to": "odd"},
            {"from": "odd", "symbol": "0", "to": "odd"}, {"from": "odd", "symbol": "1", "to": "even"},
        ]}
    if pattern == "exactly-two-ones":
        states = ["q0", "q1", "q2", "dead"]
        transitions = []
        for state, on_one in (("q0", "q1"), ("q1", "q2"), ("q2", "dead"), ("dead", "dead")):
            transitions.extend([{"from": state, "symbol": "0", "to": state}, {"from": state, "symbol": "1", "to": on_one}])
        return {**common, "states": states, "acceptingStates": ["q2"], "description": "Accept exactly two occurrences of 1; any third 1 enters the rejecting sink.", "transitions": transitions}
    if pattern == "contains-101":
        return {**common, "states": ["q0", "q1", "q2", "q3"], "acceptingStates": ["q3"], "description": "Track the longest suffix that is also a prefix of 101; q3 records that 101 has appeared.", "transitions": [
            {"from": "q0", "symbol": "0", "to": "q0"}, {"from": "q0", "symbol": "1", "to": "q1"},
            {"from": "q1", "symbol": "0", "to": "q2"}, {"from": "q1", "symbol": "1", "to": "q1"},
            {"from": "q2", "symbol": "0", "to": "q0"}, {"from": "q2", "symbol": "1", "to": "q3"},
            {"from": "q3", "symbol": "0", "to": "q3"}, {"from": "q3", "symbol": "1", "to": "q3"},
        ]}
    if pattern == "binary-divisible-by-3":
        return {**common, "states": ["start", "r0", "r1", "r2"], "acceptingStates": ["r0"], "description": "Each state stores the remainder r of the consumed binary prefix; the next remainder is (2r + bit) mod 3. The empty string is rejected.", "transitions": [
            {"from": "start", "symbol": "0", "to": "r0"}, {"from": "start", "symbol": "1", "to": "r1"},
            {"from": "r0", "symbol": "0", "to": "r0"}, {"from": "r0", "symbol": "1", "to": "r1"},
            {"from": "r1", "symbol": "0", "to": "r2"}, {"from": "r1", "symbol": "1", "to": "r0"},
            {"from": "r2", "symbol": "0", "to": "r1"}, {"from": "r2", "symbol": "1", "to": "r2"},
        ]}
    if pattern == "alternating":
        return {**common, "states": ["start", "last-0", "last-1", "dead"], "acceptingStates": ["start", "last-0", "last-1"], "description": "Accept binary strings with no equal adjacent symbols, including the empty string.", "transitions": [
            {"from": "start", "symbol": "0", "to": "last-0"}, {"from": "start", "symbol": "1", "to": "last-1"},
            {"from": "last-0", "symbol": "0", "to": "dead"}, {"from": "last-0", "symbol": "1", "to": "last-1"},
            {"from": "last-1", "symbol": "0", "to": "last-0"}, {"from": "last-1", "symbol": "1", "to": "dead"},
            {"from": "dead", "symbol": "0", "to": "dead"}, {"from": "dead", "symbol": "1", "to": "dead"},
        ]}
    raise ValueError(f"Unknown pattern automaton '{pattern}'.")


def build_pda_model(model_id: str = "balanced-parentheses") -> Dict[str, Any]:
    """Return a nondeterministic PDA for the Dyck language with one bracket type."""
    epsilon = "ε"
    if model_id == "balanced-brackets":
        pairs = {"(": ")", "[": "]", "{": "}"}
        stack_symbols = ["Z", *pairs]
        transitions = []
        for opening, closing in pairs.items():
            for top in stack_symbols:
                transitions.append({"from": "q0", "read": opening, "pop": top, "push": top + opening, "to": "q0"})
            transitions.append({"from": "q0", "read": closing, "pop": opening, "push": "", "to": "q0"})
        transitions.append({"from": "q0", "read": epsilon, "pop": "Z", "push": "", "to": "qAccept"})
        return {"modelId": model_id, "states": ["q0", "qAccept"], "alphabet": ["(", ")", "[", "]", "{", "}"], "stackAlphabet": stack_symbols, "initialState": "q0", "initialStackSymbol": "Z", "acceptingStates": ["qAccept"], "acceptance": "final_state", "transitions": transitions, "inputString": "{[()()]}", "description": "The stack stores bracket types and nesting depth; every closing bracket must match the most recent opening bracket."}
    if model_id == "anbn":
        return {"modelId": model_id, "states": ["push-a", "pop-a", "qAccept"], "alphabet": ["a", "b"], "stackAlphabet": ["Z", "A"], "initialState": "push-a", "initialStackSymbol": "Z", "acceptingStates": ["qAccept"], "acceptance": "final_state", "transitions": [
            {"from": "push-a", "read": "a", "pop": "Z", "push": "ZA", "to": "push-a"},
            {"from": "push-a", "read": "a", "pop": "A", "push": "AA", "to": "push-a"},
            {"from": "push-a", "read": "b", "pop": "A", "push": "", "to": "pop-a"},
            {"from": "pop-a", "read": "b", "pop": "A", "push": "", "to": "pop-a"},
            {"from": "pop-a", "read": epsilon, "pop": "Z", "push": "", "to": "qAccept"},
        ], "inputString": "aaabbb", "description": "Push one marker for each a, then pop one for each b. This deterministic PDA accepts {aⁿbⁿ | n ≥ 1}."}
    if model_id == "binary-palindrome":
        stack_symbols = ["Z", "0", "1"]
        transitions = []
        for symbol in ("0", "1"):
            for top in stack_symbols:
                transitions.extend([
                    {"from": "push-left", "read": symbol, "pop": top, "push": top + symbol, "to": "push-left"},
                    {"from": "push-left", "read": symbol, "pop": top, "push": top, "to": "match-right"},
                ])
            for top in stack_symbols:
                transitions.append({"from": "push-left", "read": epsilon, "pop": top, "push": top, "to": "match-right"})
            transitions.append({"from": "match-right", "read": symbol, "pop": symbol, "push": "", "to": "match-right"})
        transitions.append({"from": "match-right", "read": epsilon, "pop": "Z", "push": "", "to": "qAccept"})
        return {"modelId": model_id, "states": ["push-left", "match-right", "qAccept"], "alphabet": ["0", "1"], "stackAlphabet": stack_symbols, "initialState": "push-left", "initialStackSymbol": "Z", "acceptingStates": ["qAccept"], "acceptance": "final_state", "transitions": transitions, "inputString": "01110", "description": "Nondeterministically guess the midpoint, optionally consume one center symbol, then match the right half against the stack."}
    if model_id != "balanced-parentheses":
        raise ValueError(f"Unknown PDA model '{model_id}'.")
    return {
        "modelId": model_id,
        "states": ["q0", "qAccept"],
        "alphabet": ["(", ")"],
        "stackAlphabet": ["Z", "("],
        "initialState": "q0",
        "initialStackSymbol": "Z",
        "acceptingStates": ["qAccept"],
        "acceptance": "final_state",
        "transitions": [
            {"from": "q0", "read": "(", "pop": "Z", "push": "Z(", "to": "q0"},
            {"from": "q0", "read": "(", "pop": "(", "push": "((", "to": "q0"},
            {"from": "q0", "read": ")", "pop": "(", "push": "", "to": "q0"},
            {"from": "q0", "read": "ε", "pop": "Z", "push": "", "to": "qAccept"},
        ],
        "inputString": "(()())",
    }


def build_turing_model(model_id: str = "unary-increment") -> Dict[str, Any]:
    """Return a deterministic single-tape TM that maps 1^n to 1^(n+1)."""
    base = {"modelId": model_id, "rejectState": "reject", "blankSymbol": "_"}
    if model_id == "binary-increment":
        transitions = [{"from": "scan", "read": bit, "write": bit, "move": "R", "to": "scan"} for bit in ("0", "1")]
        transitions.extend([
            {"from": "scan", "read": "_", "write": "_", "move": "L", "to": "carry"},
            {"from": "carry", "read": "1", "write": "0", "move": "L", "to": "carry"},
            {"from": "carry", "read": "0", "write": "1", "move": "S", "to": "accept"},
            {"from": "carry", "read": "_", "write": "1", "move": "S", "to": "accept"},
        ])
        return {**base, "states": ["scan", "carry", "accept", "reject"], "inputAlphabet": ["0", "1"], "tapeAlphabet": ["0", "1", "_"], "initialState": "scan", "acceptState": "accept", "transitions": transitions, "inputString": "1011", "description": "Scan to the right end, propagate carry through trailing ones, then halt with the incremented binary numeral. Empty input is interpreted as zero."}
    if model_id == "binary-palindrome":
        transitions = []
        for symbol, marker, seek_state, check_state in (("0", "X", "seek-zero", "check-zero"), ("1", "Y", "seek-one", "check-one")):
            transitions.append({"from": "start", "read": symbol, "write": marker, "move": "R", "to": seek_state})
            for cell in ("0", "1", "X", "Y"):
                transitions.append({"from": seek_state, "read": cell, "write": cell, "move": "R", "to": seek_state})
            transitions.append({"from": seek_state, "read": "_", "write": "_", "move": "L", "to": check_state})
            for matched in ("X", "Y"):
                transitions.append({"from": check_state, "read": matched, "write": matched, "move": "L", "to": check_state})
            transitions.append({"from": check_state, "read": symbol, "write": marker, "move": "L", "to": "rewind"})
            transitions.append({"from": check_state, "read": "_", "write": "_", "move": "S", "to": "accept"})
            other = "1" if symbol == "0" else "0"
            transitions.append({"from": check_state, "read": other, "write": other, "move": "S", "to": "reject"})
        for cell in ("0", "1", "X", "Y"):
            transitions.append({"from": "rewind", "read": cell, "write": cell, "move": "L", "to": "rewind"})
        transitions.append({"from": "rewind", "read": "_", "write": "_", "move": "R", "to": "start"})
        transitions.extend({"from": "start", "read": marker, "write": marker, "move": "R", "to": "start"} for marker in ("X", "Y"))
        transitions.append({"from": "start", "read": "_", "write": "_", "move": "S", "to": "accept"})
        return {**base, "states": ["start", "seek-zero", "seek-one", "check-zero", "check-one", "rewind", "accept", "reject"], "inputAlphabet": ["0", "1"], "tapeAlphabet": ["0", "1", "X", "Y", "_"], "initialState": "start", "acceptState": "accept", "transitions": transitions, "inputString": "01110", "description": "Mark and compare the leftmost and rightmost unprocessed symbols, then rewind. This deterministic single-tape decider accepts exactly the binary palindromes, including ε."}
    if model_id != "unary-increment":
        raise ValueError(f"Unknown Turing-machine model '{model_id}'.")
    return {
        "modelId": model_id,
        "states": ["scan", "accept", "reject"],
        "inputAlphabet": ["1"],
        "tapeAlphabet": ["1", "_"],
        "initialState": "scan",
        "acceptState": "accept",
        "rejectState": "reject",
        "blankSymbol": "_",
        "transitions": [
            {"from": "scan", "read": "1", "write": "1", "move": "R", "to": "scan"},
            {"from": "scan", "read": "_", "write": "1", "move": "S", "to": "accept"},
        ],
        "inputString": "111",
    }


def validate_automaton(states: Iterable[str], alphabet: Iterable[str], transitions: Iterable[Dict[str, str]], initial_state: str, accepting_states: Iterable[str]) -> List[str]:
    """Validate the automaton before running it."""
    state_set = set(states)
    accepting_set = set(accepting_states)
    errors: List[str] = []

    if not initial_state:
        errors.append("Initial state is required.")
    elif initial_state not in state_set:
        errors.append(f"Initial state '{initial_state}' is not in the states list.")

    for state in accepting_set:
        if state not in state_set:
            errors.append(f"Accepting state '{state}' is not defined in the states list.")

    for transition in transitions:
        source = transition.get("from")
        symbol = transition.get("symbol")
        target = transition.get("to")
        if source not in state_set:
            errors.append(f"Transition source '{source}' is invalid.")
        if target not in state_set:
            errors.append(f"Transition target '{target}' is invalid.")
        if symbol and symbol not in alphabet and symbol not in {"ε", "epsilon", "eps"}:
            errors.append(f"Symbol '{symbol}' is not present in the alphabet.")

    return errors


def _build_transition_map(transitions: Iterable[Dict[str, str]]) -> Dict[Tuple[str, str], str]:
    mapping: Dict[Tuple[str, str], str] = {}
    for transition in transitions:
        key = (transition["from"], transition["symbol"])
        mapping[key] = transition["to"]
    return mapping


def run_dfa(states: Iterable[str], alphabet: Iterable[str], transitions: Iterable[Dict[str, str]], initial_state: str, accepting_states: Iterable[str], input_string: str) -> Dict[str, Any]:
    """Execute a deterministic finite automaton against an input string."""
    state_list = list(states)
    alphabet_set = set(alphabet)
    accepting_set = set(accepting_states)
    transition_list = list(transitions)
    errors = validate_automaton(state_list, alphabet_set, transition_list, initial_state, accepting_set)
    if errors:
        raise ValueError("; ".join(errors))

    seen_transitions: Set[Tuple[str, str]] = set()
    for transition in transition_list:
        symbol = transition["symbol"]
        if symbol in {"ε", "epsilon", "eps", ""}:
            raise ValueError("A DFA cannot contain epsilon transitions.")
        key = (transition["from"], symbol)
        if key in seen_transitions:
            raise ValueError(f"DFA is nondeterministic: multiple transitions leave '{key[0]}' on '{key[1]}'.")
        seen_transitions.add(key)

    if not input_string:
        current_state = initial_state
        accepted = current_state in accepting_set
        return {
            "accepted": accepted,
            "finalState": current_state,
            "executionTrace": [{"step": 0, "symbol": "", "currentState": current_state, "nextState": current_state, "accepted": accepted}],
            "visitedStates": [current_state],
            "transitionSequence": [],
            "explanation": "The empty string is evaluated from the initial state.",
        }

    transition_map = _build_transition_map(transition_list)
    current_state = initial_state
    trace: List[Dict[str, Any]] = []
    visited = [current_state]

    for idx, symbol in enumerate(input_string):
        if symbol not in alphabet_set:
            raise ValueError(f"Symbol '{symbol}' is not in the automaton alphabet.")
        next_state = transition_map.get((current_state, symbol))
        if next_state is None:
            trace.append({"step": idx, "symbol": symbol, "currentState": current_state, "nextState": None, "accepted": False})
            return {
                "accepted": False,
                "finalState": current_state,
                "executionTrace": trace,
                "visitedStates": visited,
                "transitionSequence": [entry for entry in trace if entry["nextState"] is not None],
                "explanation": f"The DFA rejected the string because there is no transition from state '{current_state}' on symbol '{symbol}'.",
            }

        trace.append({"step": idx, "symbol": symbol, "currentState": current_state, "nextState": next_state, "accepted": False})
        current_state = next_state
        visited.append(current_state)

    accepted = current_state in accepting_set
    for entry in trace:
        entry["accepted"] = accepted

    return {
        "accepted": accepted,
        "finalState": current_state,
        "executionTrace": trace,
        "visitedStates": visited,
        "transitionSequence": [entry for entry in trace if entry["nextState"] is not None],
        "explanation": "The fanout of the DFA is deterministic; the final state determines acceptance.",
    }


def run_nfa(states: Iterable[str], alphabet: Iterable[str], transitions: Iterable[Dict[str, str]], initial_state: str, accepting_states: Iterable[str], input_string: str) -> Dict[str, Any]:
    """Execute a nondeterministic finite automaton against an input string."""
    state_list = list(states)
    alphabet_set = set(alphabet)
    accepting_set = set(accepting_states)
    transition_list = list(transitions)
    errors = validate_automaton(state_list, alphabet_set, transition_list, initial_state, accepting_set)
    if errors:
        raise ValueError("; ".join(errors))

    transition_groups: Dict[Tuple[str, str], Set[str]] = {}
    for transition in transition_list:
        key = (transition["from"], transition["symbol"])
        transition_groups.setdefault(key, set()).add(transition["to"])

    epsilon_symbols = {"ε", "epsilon", "eps", ""}

    def epsilon_closure(seed_states: Set[str]) -> Set[str]:
        closure = set(seed_states)
        pending = list(seed_states)
        while pending:
            state = pending.pop()
            epsilon_targets: Set[str] = set()
            for epsilon in {"ε", "epsilon", "eps", ""}:
                epsilon_targets |= transition_groups.get((state, epsilon), set())
            for target in epsilon_targets:
                if target not in closure:
                    closure.add(target)
                    pending.append(target)
        return closure

    active_states = epsilon_closure({initial_state})
    trace: List[Dict[str, Any]] = []
    visited = [sorted(active_states)]

    for idx, symbol in enumerate(input_string):
        if symbol not in alphabet_set:
            raise ValueError(f"Symbol '{symbol}' is not in the automaton alphabet.")
        next_states: Set[str] = set()
        for state in active_states:
            next_states |= transition_groups.get((state, symbol), set())
        active_states = epsilon_closure(next_states)
        trace.append({"step": idx, "symbol": symbol, "currentStates": sorted(active_states), "nextStates": sorted(next_states), "epsilonClosure": sorted(active_states - next_states), "accepted": False})
        visited.append(sorted(active_states))

    accepted = bool(active_states & accepting_set)
    for entry in trace:
        entry["accepted"] = accepted

    return {
        "accepted": accepted,
        "finalState": sorted(active_states),
        "executionTrace": trace,
        "visitedStates": visited,
        "transitionSequence": [
            {"step": entry["step"], "symbol": entry["symbol"], "activeStates": entry["currentStates"]}
            for entry in trace
        ],
        "explanation": "An NFA accepts if at least one active computation reaches an accepting state after processing the full input.",
    }


def convert_nfa_to_dfa(states: Iterable[str], alphabet: Iterable[str], transitions: Iterable[Dict[str, str]], initial_state: str, accepting_states: Iterable[str]) -> Dict[str, Any]:
    """Convert an NFA, including epsilon transitions, using subset construction."""
    state_list = list(states)
    alphabet_list = list(alphabet)
    transition_list = list(transitions)
    accepting_set = set(accepting_states)
    errors = validate_automaton(state_list, alphabet_list, transition_list, initial_state, accepting_set)
    if errors:
        raise ValueError("; ".join(errors))

    transition_groups: Dict[Tuple[str, str], Set[str]] = {}
    for transition in transition_list:
        transition_groups.setdefault((transition["from"], transition["symbol"]), set()).add(transition["to"])

    epsilon_symbols = {"ε", "epsilon", "eps", ""}

    def epsilon_closure(seed_states: Set[str]) -> frozenset[str]:
        closure = set(seed_states)
        pending = list(seed_states)
        while pending:
            state = pending.pop()
            for epsilon in epsilon_symbols:
                for target in transition_groups.get((state, epsilon), set()):
                    if target not in closure:
                        closure.add(target)
                        pending.append(target)
        return frozenset(closure)

    start = epsilon_closure({initial_state})
    subsets = [start]
    subset_names = {start: "{" + ",".join(sorted(start)) + "}"}
    dfa_transitions: List[Dict[str, str]] = []
    trace: List[Dict[str, Any]] = []
    cursor = 0

    while cursor < len(subsets):
        subset = subsets[cursor]
        source_name = subset_names[subset]
        for symbol in alphabet_list:
            moved: Set[str] = set()
            for state in subset:
                moved |= transition_groups.get((state, symbol), set())
            target_subset = epsilon_closure(moved)
            if target_subset not in subset_names:
                subset_names[target_subset] = "{" + ",".join(sorted(target_subset)) + "}" if target_subset else "∅"
                subsets.append(target_subset)
            target_name = subset_names[target_subset]
            dfa_transitions.append({"from": source_name, "symbol": symbol, "to": target_name})
            trace.append({"from": source_name, "symbol": symbol, "moved": sorted(moved), "epsilonClosure": sorted(target_subset), "to": target_name})
        cursor += 1

    dfa_states = [subset_names[subset] for subset in subsets]
    dfa_accepting = [subset_names[subset] for subset in subsets if accepting_set.intersection(subset)]
    return {
        "states": dfa_states,
        "alphabet": alphabet_list,
        "transitions": dfa_transitions,
        "initialState": subset_names[start],
        "acceptingStates": dfa_accepting,
        "subsets": {subset_names[subset]: sorted(subset) for subset in subsets},
        "trace": trace,
    }


def run_pda(
    states: Iterable[str],
    alphabet: Iterable[str],
    stack_alphabet: Iterable[str],
    transitions: Iterable[Dict[str, str]],
    initial_state: str,
    initial_stack_symbol: str,
    accepting_states: Iterable[str],
    input_string: str,
    acceptance: str = "final_state",
    max_configurations: int = 10000,
) -> Dict[str, Any]:
    """Run an NPDA by breadth-first configuration layers with epsilon closure."""
    state_set = set(states)
    alphabet_set = set(alphabet)
    stack_alphabet_set = set(stack_alphabet)
    accepting_set = set(accepting_states)
    transition_list = list(transitions)
    if initial_state not in state_set:
        raise ValueError("Initial PDA state is not defined.")
    if initial_stack_symbol not in stack_alphabet_set:
        raise ValueError("Initial stack symbol is not in the stack alphabet.")
    if not accepting_set <= state_set:
        raise ValueError("An accepting PDA state is not defined.")
    if acceptance not in {"final_state", "empty_stack", "final_state_and_empty_stack"}:
        raise ValueError("Unsupported PDA acceptance mode.")
    if any(symbol not in alphabet_set for symbol in input_string):
        raise ValueError("Input contains a symbol outside the PDA alphabet.")

    for transition in transition_list:
        if transition.get("from") not in state_set or transition.get("to") not in state_set:
            raise ValueError("PDA transition references an undefined state.")
        read = transition.get("read", "ε")
        pop = transition.get("pop", "")
        push = transition.get("push", "")
        if read not in alphabet_set and read not in {"ε", "epsilon", ""}:
            raise ValueError(f"PDA transition reads invalid symbol '{read}'.")
        if pop and pop not in stack_alphabet_set:
            raise ValueError(f"PDA transition pops invalid stack symbol '{pop}'.")
        if any(symbol not in stack_alphabet_set for symbol in push):
            raise ValueError("PDA transition pushes a symbol outside the stack alphabet.")

    Config = Tuple[str, Tuple[str, ...]]
    initial: Config = (initial_state, (initial_stack_symbol,))
    total_examined = 0

    def enabled(config: Config, read_symbol: str, epsilon_only: bool = False) -> List[Tuple[Config, Dict[str, str]]]:
        state, stack = config
        results: List[Tuple[Config, Dict[str, str]]] = []
        for transition in transition_list:
            read = transition.get("read", "ε") or "ε"
            if transition["from"] != state or (read not in {"ε", "epsilon"} if epsilon_only else read != read_symbol):
                continue
            pop = transition.get("pop", "")
            if pop and (not stack or stack[-1] != pop):
                continue
            remaining = stack[:-1] if pop else stack
            pushed = tuple(transition.get("push", ""))
            results.append(((transition["to"], remaining + pushed), transition))
        return results

    def closure(configs: Set[Config]) -> Tuple[Set[Config], List[Dict[str, str]]]:
        nonlocal total_examined
        result = set(configs)
        pending = list(configs)
        events: List[Dict[str, str]] = []
        while pending:
            config = pending.pop(0)
            total_examined += 1
            if total_examined > max_configurations:
                raise ValueError("PDA configuration limit reached; check for unbounded epsilon stack growth.")
            for next_config, transition in enabled(config, "", epsilon_only=True):
                events.append(transition)
                if next_config not in result:
                    result.add(next_config)
                    pending.append(next_config)
        return result, events

    current, initial_epsilon_events = closure({initial})
    trace: List[Dict[str, Any]] = [{"step": 0, "read": "ε", "configurations": [{"state": state, "stack": list(stack)} for state, stack in sorted(current)], "epsilonClosure": True, "transitions": initial_epsilon_events}]
    for index, symbol in enumerate(input_string):
        advanced: Set[Config] = set()
        events: List[Dict[str, str]] = []
        for config in current:
            transitions_for_config = enabled(config, symbol)
            advanced.update(next_config for next_config, _ in transitions_for_config)
            events.extend(transition for _, transition in transitions_for_config)
        current, epsilon_events = closure(advanced)
        events.extend(epsilon_events)
        trace.append({"step": index + 1, "read": symbol, "configurations": [{"state": state, "stack": list(stack)} for state, stack in sorted(current)], "epsilonClosure": False, "transitions": events})

    def is_accepting(config: Config) -> bool:
        state, stack = config
        final_ok = state in accepting_set
        empty_ok = not stack
        if acceptance == "empty_stack":
            return empty_ok
        if acceptance == "final_state_and_empty_stack":
            return final_ok and empty_ok
        return final_ok

    accepted = any(is_accepting(config) for config in current)
    return {
        "accepted": accepted,
        "acceptanceMode": acceptance,
        "finalConfigurations": [{"state": state, "stack": list(stack), "accepting": is_accepting((state, stack))} for state, stack in sorted(current)],
        "trace": trace,
        "explanation": "The PDA accepts when at least one computation consumes the full input and meets its selected acceptance condition.",
    }


def run_turing_machine(
    states: Iterable[str],
    input_alphabet: Iterable[str],
    tape_alphabet: Iterable[str],
    transitions: Iterable[Dict[str, str]],
    initial_state: str,
    accept_state: str,
    reject_state: str,
    input_string: str,
    blank_symbol: str = "_",
    max_steps: int = 500,
) -> Dict[str, Any]:
    """Run a deterministic single-tape Turing machine with an explicit step bound."""
    state_set = set(states)
    input_set = set(input_alphabet)
    tape_set = set(tape_alphabet)
    if initial_state not in state_set or accept_state not in state_set or reject_state not in state_set:
        raise ValueError("Turing machine initial, accept, and reject states must be defined.")
    if blank_symbol not in tape_set or not input_set <= tape_set:
        raise ValueError("The tape alphabet must include the blank and every input symbol.")
    if any(symbol not in input_set for symbol in input_string):
        raise ValueError("Input contains a symbol outside the Turing machine input alphabet.")
    if max_steps < 1 or max_steps > 10000:
        raise ValueError("Turing machine step limit must be between 1 and 10000.")

    transition_map: Dict[Tuple[str, str], Dict[str, str]] = {}
    for transition in transitions:
        state = transition.get("from")
        read = transition.get("read")
        write = transition.get("write")
        move = transition.get("move")
        target = transition.get("to")
        if state not in state_set or target not in state_set:
            raise ValueError("Turing transition references an undefined state.")
        if read not in tape_set or write not in tape_set:
            raise ValueError("Turing transition reads or writes a symbol outside the tape alphabet.")
        if move not in {"L", "R", "S"}:
            raise ValueError("Turing head movement must be L, R, or S.")
        key = (state, read)
        if key in transition_map:
            raise ValueError(f"Turing machine is nondeterministic at state '{state}' reading '{read}'.")
        transition_map[key] = transition

    tape = {index: symbol for index, symbol in enumerate(input_string)}
    head = 0
    state = initial_state
    trace: List[Dict[str, Any]] = []

    def tape_snapshot() -> List[Dict[str, Any]]:
        left = min(-1, head - 3)
        right = max(len(input_string), head + 4)
        return [{"index": index, "symbol": tape.get(index, blank_symbol), "head": index == head} for index in range(left, right + 1)]

    trace.append({"step": 0, "state": state, "head": head, "tape": tape_snapshot(), "action": "start"})
    halt_reason = "No transition is defined for this state and tape symbol."
    for step in range(1, max_steps + 1):
        if state in {accept_state, reject_state}:
            break
        read = tape.get(head, blank_symbol)
        transition = transition_map.get((state, read))
        if transition is None:
            break
        old_state = state
        tape[head] = transition["write"]
        state = transition["to"]
        head += {"L": -1, "R": 1, "S": 0}[transition["move"]]
        trace.append({"step": step, "state": state, "previousState": old_state, "read": read, "write": transition["write"], "move": transition["move"], "head": head, "tape": tape_snapshot(), "action": "transition"})
        if state in {accept_state, reject_state}:
            halt_reason = "Machine entered its accept state." if state == accept_state else "Machine entered its reject state."
            break
    else:
        halt_reason = f"Machine stopped at the {max_steps}-step safety limit."

    accepted = state == accept_state
    halted = state in {accept_state, reject_state} or (state, tape.get(head, blank_symbol)) not in transition_map
    return {
        "accepted": accepted,
        "halted": halted,
        "finalState": state,
        "head": head,
        "tape": tape_snapshot(),
        "steps": len(trace) - 1,
        "trace": trace,
        "explanation": halt_reason,
    }
