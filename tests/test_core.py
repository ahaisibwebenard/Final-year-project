from itertools import product

from backend.app.automata.engine import build_pattern_automaton, build_pda_model, build_turing_model, convert_nfa_to_dfa, run_dfa, run_nfa, run_pda, run_turing_machine
from backend.app.data_structures.structures import BinarySearchTree, Graph, LinkedList, Queue, Stack, binary_search, bubble_sort, linear_search


def test_dfa_accepts_valid_string():
    result = run_dfa(
        states=["q0", "q1", "q2"],
        alphabet=["0", "1"],
        transitions=[
            {"from": "q0", "symbol": "1", "to": "q1"},
            {"from": "q1", "symbol": "0", "to": "q2"},
            {"from": "q2", "symbol": "1", "to": "q1"},
        ],
        initial_state="q0",
        accepting_states=["q2"],
        input_string="10",
    )
    assert result["accepted"] is True


def test_dfa_rejects_invalid_string():
    result = run_dfa(
        states=["q0", "q1"],
        alphabet=["0", "1"],
        transitions=[
            {"from": "q0", "symbol": "1", "to": "q1"},
        ],
        initial_state="q0",
        accepting_states=["q1"],
        input_string="0",
    )
    assert result["accepted"] is False


def test_nfa_accepts_some_path():
    result = run_nfa(
        states=["q0", "q1", "q2"],
        alphabet=["0", "1"],
        transitions=[
            {"from": "q0", "symbol": "1", "to": "q1"},
            {"from": "q0", "symbol": "1", "to": "q2"},
            {"from": "q1", "symbol": "0", "to": "q2"},
        ],
        initial_state="q0",
        accepting_states=["q2"],
        input_string="10",
    )
    assert result["accepted"] is True


def test_epsilon_nfa_accepts_empty_string_via_closure():
    result = run_nfa(
        states=["q0", "q1"],
        alphabet=["0", "1"],
        transitions=[{"from": "q0", "symbol": "ε", "to": "q1"}],
        initial_state="q0",
        accepting_states=["q1"],
        input_string="",
    )
    assert result["accepted"] is True
    assert result["visitedStates"] == [["q0", "q1"]]


def test_epsilon_nfa_applies_closure_after_input_symbol():
    result = run_nfa(
        states=["q0", "q1", "q2"],
        alphabet=["0", "1"],
        transitions=[
            {"from": "q0", "symbol": "0", "to": "q1"},
            {"from": "q1", "symbol": "epsilon", "to": "q2"},
        ],
        initial_state="q0",
        accepting_states=["q2"],
        input_string="0",
    )
    assert result["accepted"] is True
    assert result["visitedStates"][-1] == ["q1", "q2"]


def test_nfa_to_dfa_conversion_preserves_acceptance():
    states = ["s", "a", "f"]
    alphabet = ["0", "1"]
    transitions = [
        {"from": "s", "symbol": "ε", "to": "a"},
        {"from": "a", "symbol": "0", "to": "f"},
    ]
    converted = convert_nfa_to_dfa(states, alphabet, transitions, "s", ["f"])
    for text in ["", "0", "1", "00", "01"]:
        nfa_result = run_nfa(states, alphabet, transitions, "s", ["f"], text)
        dfa_result = run_dfa(converted["states"], alphabet, converted["transitions"], converted["initialState"], converted["acceptingStates"], text)
        assert dfa_result["accepted"] == nfa_result["accepted"]


def test_pattern_automata_match_their_languages_for_all_short_binary_strings():
    machines = {name: build_pattern_automaton(name) for name in ["starts", "contains", "ends", "nfa-contains", "epsilon"]}
    for length in range(9):
        for symbols in product("01", repeat=length):
            text = "".join(symbols)
            expected = {
                "starts": text.startswith("01"),
                "contains": "01" in text,
                "ends": text.endswith("01"),
                "nfa-contains": "01" in text,
                "epsilon": "01" in text,
            }
            for name, machine in machines.items():
                runner = run_nfa if machine.get("nondeterministic") else run_dfa
                result = runner(machine["states"], machine["alphabet"], machine["transitions"], machine["initialState"], machine["acceptingStates"], text)
                assert result["accepted"] is expected[name], (name, text)


def test_balanced_parentheses_pda_accepts_balanced_and_empty_inputs():
    model = build_pda_model()
    for text in ["", "()", "(())", "()()", "(()())"]:
        result = run_pda(model["states"], model["alphabet"], model["stackAlphabet"], model["transitions"], model["initialState"], model["initialStackSymbol"], model["acceptingStates"], text)
        assert result["accepted"] is True, text


def test_balanced_parentheses_pda_rejects_unbalanced_inputs():
    model = build_pda_model()
    for text in ["(", ")", ")(", "(()", "())"]:
        result = run_pda(model["states"], model["alphabet"], model["stackAlphabet"], model["transitions"], model["initialState"], model["initialStackSymbol"], model["acceptingStates"], text)
        assert result["accepted"] is False, text


def test_balanced_parentheses_pda_matches_language_for_all_short_inputs():
    from itertools import product

    model = build_pda_model()
    for length in range(9):
        for symbols in product("()", repeat=length):
            text = "".join(symbols)
            depth = 0
            balanced = True
            for symbol in text:
                depth += 1 if symbol == "(" else -1
                if depth < 0:
                    balanced = False
                    break
            balanced = balanced and depth == 0
            result = run_pda(model["states"], model["alphabet"], model["stackAlphabet"], model["transitions"], model["initialState"], model["initialStackSymbol"], model["acceptingStates"], text)
            assert result["accepted"] is balanced, text


def test_unary_increment_turing_machine_writes_one_and_halts():
    model = build_turing_model()
    result = run_turing_machine(model["states"], model["inputAlphabet"], model["tapeAlphabet"], model["transitions"], model["initialState"], model["acceptState"], model["rejectState"], model["inputString"])
    nonblank = "".join(cell["symbol"] for cell in result["tape"] if cell["symbol"] != model["blankSymbol"])
    assert result["accepted"] is True
    assert result["halted"] is True
    assert nonblank == "1111"
    assert result["steps"] == 4
    assert result["tape"][next(index for index, cell in enumerate(result["tape"]) if cell["head"])]["symbol"] == "1"


def test_turing_machine_rejects_symbols_outside_input_alphabet():
    model = build_turing_model()
    try:
        run_turing_machine(model["states"], model["inputAlphabet"], model["tapeAlphabet"], model["transitions"], model["initialState"], model["acceptState"], model["rejectState"], "10")
    except ValueError as error:
        assert "input alphabet" in str(error)
    else:
        raise AssertionError("Invalid TM input should be rejected before execution.")


def test_unary_increment_machine_increments_all_short_unary_inputs():
    model = build_turing_model()
    for length in range(9):
        text = "1" * length
        result = run_turing_machine(model["states"], model["inputAlphabet"], model["tapeAlphabet"], model["transitions"], model["initialState"], model["acceptState"], model["rejectState"], text)
        written = "".join(cell["symbol"] for cell in result["tape"] if cell["symbol"] != model["blankSymbol"])
        assert result["accepted"] is True
        assert written == "1" * (length + 1)


def test_turing_machine_reports_step_limit_without_claiming_halt():
    result = run_turing_machine(
        states=["loop", "accept", "reject"],
        input_alphabet=["1"],
        tape_alphabet=["1", "_"],
        transitions=[{"from": "loop", "read": "1", "write": "1", "move": "S", "to": "loop"}],
        initial_state="loop",
        accept_state="accept",
        reject_state="reject",
        input_string="1",
        max_steps=3,
    )
    assert result["steps"] == 3
    assert result["halted"] is False
    assert result["accepted"] is False


def test_stack_push_pop():
    stack = Stack([10, 20])
    stack.push(30)
    popped = stack.pop()
    assert popped["value"] == 30
    assert stack.items == [10, 20]


def test_queue_enqueue_dequeue():
    queue = Queue([10, 20])
    queue.enqueue(30)
    dequeued = queue.dequeue()
    assert dequeued["value"] == 10
    assert queue.items == [20, 30]


def test_linked_list_insert_and_delete():
    linked_list = LinkedList([10, 20])
    linked_list.insert_at_beginning(5)
    linked_list.delete(20)
    assert linked_list.to_list() == [5, 10]


def test_bst_insert_and_search():
    tree = BinarySearchTree([50, 30, 70])
    result = tree.search(30)
    assert result["found"] is True
    assert tree.inorder() == [30, 50, 70]


def test_graph_bfs():
    graph = Graph(directed=False)
    for vertex in ["A", "B", "C", "D"]:
        graph.add_vertex(vertex)
    graph.add_edge("A", "B")
    graph.add_edge("A", "C")
    graph.add_edge("B", "D")
    assert graph.bfs("A") == ["A", "B", "C", "D"]


def test_sorting_and_searching():
    assert bubble_sort([5, 1, 4, 2])["sortedArray"] == [1, 2, 4, 5]
    assert linear_search([4, 7, 9, 10, 12], 10)["found"] is True
    assert binary_search([4, 7, 9, 10, 12], 9)["found"] is True


def test_binary_search_returns_each_comparison():
    result = binary_search([4, 7, 9, 10, 12, 15, 20], 12)
    assert [(step["low"], step["high"], step["midValue"]) for step in result["trace"]] == [
        (0, 6, 10),
        (4, 6, 15),
        (4, 4, 12),
    ]


def test_bubble_sort_returns_comparison_frames():
    result = bubble_sort([3, 1, 2])
    assert result["sortedArray"] == [1, 2, 3]
    assert len(result["trace"]) == result["comparisons"] == 3
    assert result["trace"][0]["swapped"] is True
    assert (result["trace"][0]["leftValue"], result["trace"][0]["rightValue"]) == (3, 1)
    assert result["trace"][-1]["array"] == result["sortedArray"]
