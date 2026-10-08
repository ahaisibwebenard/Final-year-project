from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles

from backend.app.automata.engine import build_pattern_automaton, build_pda_model, build_turing_model, convert_nfa_to_dfa, run_dfa, run_nfa, run_pda, run_turing_machine
from backend.app.automata.grammars import GRAMMARS, get_grammar, parse_with_earley
from backend.app.automata.regular import compare_dfas, complement_dfa, complete_dfa, compile_regular_expression, minimize_dfa, product_dfa
from backend.app.challenges import evaluate_challenge
from backend.app.data_structures.structures import BinarySearchTree, Graph, LinkedList, Queue, Stack, binary_search, bubble_sort, insertion_sort, linear_search, merge_sort, quick_sort, selection_sort

app = FastAPI(title="Computer Science Learning Visualizer")
FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8001", "http://localhost:8001", "http://127.0.0.1:8080", "http://localhost:8080", "http://127.0.0.1:8081", "http://localhost:8081", "http://127.0.0.1:5500", "http://localhost:5500", "http://127.0.0.1:8000", "http://localhost:8000"],
    allow_origin_regex=r"https?://(?:localhost|127(?:\.\d{1,3}){3}|10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2}|[A-Za-z0-9.-]+\.local)(?::8001|:8080|:8081|:5500)",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class DFARequest(BaseModel):
    states: List[str]
    alphabet: List[str]
    transitions: List[Dict[str, str]]
    initialState: str
    acceptingStates: List[str]
    inputString: str


class NFARequest(DFARequest):
    pass


class DataStructureRequest(BaseModel):
    operation: str
    value: Any | None = None
    values: List[Any] | None = None
    position: int | None = None


class ChallengeRequest(BaseModel):
    challenge_id: str
    answer: str


class AutomatonConversionRequest(BaseModel):
    states: List[str]
    alphabet: List[str]
    transitions: List[Dict[str, str]]
    initialState: str
    acceptingStates: List[str]


class DFAMachineRequest(BaseModel):
    states: List[str]
    alphabet: List[str]
    transitions: List[Dict[str, str]]
    initialState: str
    acceptingStates: List[str]


class DFACompareRequest(BaseModel):
    left: DFAMachineRequest
    right: DFAMachineRequest


class DFAProductRequest(DFACompareRequest):
    operation: str


class RegularExpressionRequest(BaseModel):
    expression: str


class GrammarParseRequest(BaseModel):
    grammarId: str
    inputString: str


class PDARequest(BaseModel):
    states: List[str]
    alphabet: List[str]
    stackAlphabet: List[str]
    transitions: List[Dict[str, str]]
    initialState: str
    initialStackSymbol: str
    acceptingStates: List[str]
    inputString: str
    acceptance: str = "final_state"


class TuringRequest(BaseModel):
    states: List[str]
    inputAlphabet: List[str]
    tapeAlphabet: List[str]
    transitions: List[Dict[str, str]]
    initialState: str
    acceptState: str
    rejectState: str
    inputString: str
    blankSymbol: str = "_"
    maxSteps: int = 500


@app.get("/api/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def frontend_home() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/api/concepts")
def concepts() -> List[Dict[str, str]]:
    return [
        {"id": "dfa", "name": "Finite Automata", "category": "Automata"},
        {"id": "stack", "name": "Stack", "category": "Data Structures"},
        {"id": "binary-search", "name": "Binary Search", "category": "Algorithms"},
    ]


@app.get("/api/automata/patterns/{pattern_id}")
def automata_pattern(pattern_id: str) -> Dict[str, Any]:
    try:
        return build_pattern_automaton(pattern_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/automata/models/pda/{model_id}")
def pda_model(model_id: str) -> Dict[str, Any]:
    try:
        return build_pda_model(model_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/automata/models/turing/{model_id}")
def turing_model(model_id: str) -> Dict[str, Any]:
    try:
        return build_turing_model(model_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/automata/grammars")
def automata_grammars() -> List[Dict[str, Any]]:
    return [{"id": grammar_id, "name": grammar["name"], "description": grammar["description"], "alphabet": grammar["alphabet"]} for grammar_id, grammar in GRAMMARS.items()]


@app.get("/api/automata/grammars/{grammar_id}")
def automata_grammar(grammar_id: str) -> Dict[str, Any]:
    try:
        return get_grammar(grammar_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/automata/grammars/parse")
def parse_grammar(payload: GrammarParseRequest) -> Dict[str, Any]:
    try:
        return parse_with_earley(payload.grammarId, payload.inputString)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/automata/regex/compile")
def compile_regex(payload: RegularExpressionRequest) -> Dict[str, Any]:
    try:
        return compile_regular_expression(payload.expression)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/automata/complete")
def complete_automaton(payload: DFAMachineRequest) -> Dict[str, Any]:
    try:
        return complete_dfa(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/automata/complement")
def complement_automaton(payload: DFAMachineRequest) -> Dict[str, Any]:
    try:
        return complement_dfa(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/automata/minimize")
def minimize_automaton(payload: DFAMachineRequest) -> Dict[str, Any]:
    try:
        return minimize_dfa(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/automata/equivalence")
def automata_equivalence(payload: DFACompareRequest) -> Dict[str, Any]:
    try:
        return compare_dfas(payload.left.model_dump(), payload.right.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/automata/product")
def automata_product(payload: DFAProductRequest) -> Dict[str, Any]:
    try:
        return product_dfa(payload.left.model_dump(), payload.right.model_dump(), payload.operation)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/automata/run")
def run_automata(payload: DFARequest) -> Dict[str, Any]:
    try:
        result = run_dfa(payload.states, payload.alphabet, payload.transitions, payload.initialState, payload.acceptingStates, payload.inputString)
        return {"engine": "dfa", "result": result}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/automata/run-nfa")
def run_nfa_endpoint(payload: NFARequest) -> Dict[str, Any]:
    try:
        result = run_nfa(payload.states, payload.alphabet, payload.transitions, payload.initialState, payload.acceptingStates, payload.inputString)
        return {"engine": "nfa", "result": result}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/automata/convert")
def convert_automaton(payload: AutomatonConversionRequest) -> Dict[str, Any]:
    try:
        result = convert_nfa_to_dfa(payload.states, payload.alphabet, payload.transitions, payload.initialState, payload.acceptingStates)
        return {"engine": "subset-construction", "result": result}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/automata/run-pda")
def run_pda_endpoint(payload: PDARequest) -> Dict[str, Any]:
    try:
        result = run_pda(payload.states, payload.alphabet, payload.stackAlphabet, payload.transitions, payload.initialState, payload.initialStackSymbol, payload.acceptingStates, payload.inputString, payload.acceptance)
        return {"engine": "pda", "result": result}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/automata/run-turing")
def run_turing_endpoint(payload: TuringRequest) -> Dict[str, Any]:
    try:
        result = run_turing_machine(payload.states, payload.inputAlphabet, payload.tapeAlphabet, payload.transitions, payload.initialState, payload.acceptState, payload.rejectState, payload.inputString, payload.blankSymbol, payload.maxSteps)
        return {"engine": "turing", "result": result}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/data-structures/operation")
def data_structure_operation(payload: DataStructureRequest) -> Dict[str, Any]:
    if payload.operation == "stack_push":
        stack = Stack(payload.values or [])
        return stack.push(payload.value)
    if payload.operation == "stack_pop":
        stack = Stack(payload.values or [])
        return stack.pop()
    if payload.operation == "stack_peek":
        stack = Stack(payload.values or [])
        return {"operation": "PEEK", "value": stack.peek(), "stack": stack.items.copy(), "complexity": "O(1)"}
    if payload.operation == "queue_enqueue":
        queue = Queue(payload.values or [])
        return queue.enqueue(payload.value)
    if payload.operation == "queue_dequeue":
        queue = Queue(payload.values or [])
        return queue.dequeue()
    if payload.operation in {"queue_front", "queue_rear"}:
        queue = Queue(payload.values or [])
        endpoint = queue.front() if payload.operation == "queue_front" else queue.rear()
        return {"operation": payload.operation.upper(), "value": endpoint, "queue": queue.items.copy(), "complexity": "O(1)"}
    if payload.operation == "linked_list_insert":
        linked_list = LinkedList(payload.values or [])
        return linked_list.insert_at_end(payload.value)
    if payload.operation == "linked_list_insert_beginning":
        return LinkedList(payload.values or []).insert_at_beginning(payload.value)
    if payload.operation == "linked_list_insert_position":
        linked_list = LinkedList(payload.values or [])
        if payload.position is None:
            raise HTTPException(status_code=400, detail="Position is required for insertion.")
        return linked_list.insert_at_position(payload.position, payload.value)
    if payload.operation == "linked_list_delete":
        return LinkedList(payload.values or []).delete(payload.value)
    if payload.operation == "linked_list_search":
        return LinkedList(payload.values or []).search(payload.value)
    if payload.operation == "bst_insert":
        tree = BinarySearchTree(payload.values or [])
        return tree.insert(payload.value)
    if payload.operation == "bst_search":
        return BinarySearchTree(payload.values or []).search(payload.value)
    if payload.operation in {"bst_inorder", "bst_preorder", "bst_postorder"}:
        tree = BinarySearchTree(payload.values or [])
        traversal = {
            "bst_inorder": tree.inorder,
            "bst_preorder": tree.preorder,
            "bst_postorder": tree.postorder,
        }[payload.operation]()
        return {"operation": payload.operation.upper(), "result": traversal, "tree": tree.inorder(), "complexity": "O(n)"}
    if payload.operation == "graph_bfs":
        graph = Graph(directed=False)
        for vertex in ["A", "B", "C", "D"]:
            graph.add_vertex(vertex)
        graph.add_edge("A", "B")
        graph.add_edge("A", "C")
        graph.add_edge("B", "D")
        order = graph.bfs("A")
        return {"result": order, "trace": [{"vertex": vertex, "visited": order[:index + 1]} for index, vertex in enumerate(order)], "edges": [["A", "B"], ["A", "C"], ["B", "D"]]}
    if payload.operation == "graph_dfs":
        graph = Graph(directed=False)
        for vertex in ["A", "B", "C", "D"]:
            graph.add_vertex(vertex)
        graph.add_edge("A", "B")
        graph.add_edge("A", "C")
        graph.add_edge("B", "D")
        order = graph.dfs("A")
        return {"result": order, "trace": [{"vertex": vertex, "visited": order[:index + 1]} for index, vertex in enumerate(order)], "edges": [["A", "B"], ["A", "C"], ["B", "D"]]}
    if payload.operation == "linear_search":
        return linear_search(payload.values or [], payload.value)
    if payload.operation == "binary_search":
        return binary_search(payload.values or [], payload.value)
    if payload.operation == "bubble_sort":
        return bubble_sort(payload.values or [])
    if payload.operation == "selection_sort":
        return selection_sort(payload.values or [])
    if payload.operation == "insertion_sort":
        return insertion_sort(payload.values or [])
    if payload.operation == "merge_sort":
        return merge_sort(payload.values or [])
    if payload.operation == "quick_sort":
        return quick_sort(payload.values or [])
    raise HTTPException(status_code=400, detail="Unsupported operation")


@app.post("/api/challenges/validate")
def validate_challenge_route(payload: ChallengeRequest) -> Dict[str, Any]:
    try:
        result = evaluate_challenge(payload.challenge_id, payload.answer)
        return {"challenge": result}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


app.mount("/static", StaticFiles(directory=FRONTEND_DIR / "static"), name="frontend-static")
