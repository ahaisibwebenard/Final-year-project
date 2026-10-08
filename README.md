# Visualization of Challenging Computer Science Concepts

This project is a final-year Computer Science learning platform designed to help students interact with difficult CS concepts through visual explanations and guided activities.

## Project focus

- Visualize automata, data structures, and algorithms
- Provide interactive student-centered learning workflows
- Give real-time feedback through challenge validation

## Core features

- Separate Automata and Data Structures & Algorithms workspaces
- Interactive DFAs for binary strings that start with, contain, or end with `01`
- NFA and epsilon-NFA simulation with epsilon-closure visualization
- NFA-to-DFA conversion using subset construction
- Thompson construction from regular expressions (`|`, concatenation, `*`, `+`, `?`, `ε`, `∅`) into an ε-NFA
- DFA completion, complement, minimization, product constructions, and equivalence with shortest counterexamples
- PDA simulations for balanced brackets, `aⁿbⁿ`, and binary palindromes, with configurations and stack changes
- Earley chart parsing for context-free grammars, including nullable and left-recursive productions
- Single-tape Turing machine simulations for unary increment, binary increment, and binary palindrome decision
- Reference notes on formal languages, closure, pumping lemmas, Chomsky hierarchy, and decidability
- Student-entered animation duration in seconds, saved between visits
- Stack, queue, linked list, binary search tree, BFS, and DFS operations
- Separate dashboard categories for data structures, searching, sorting, and graph algorithms
- Linear and binary search; bubble, selection, insertion, merge, and quick sort

## Tech stack

- Python 3.13
- FastAPI
- JavaScript + HTML + CSS
- Pytest for regression testing

## Run the project

Start the app from the project root:

1. Run the backend and frontend together:
   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
   ```
2. Open on this computer:
   ```text
   http://127.0.0.1:8000/
   ```

3. To open on another device connected to the same Wi-Fi, find this computer's IPv4 address with `ipconfig`, then browse to `http://<computer-ip>:8000/`.

Keep the terminal open while using the app. If Windows Firewall prompts for access, allow Python on **Private networks**. Do not expose the development server directly to the public internet.

## Validation

The regex editor treats each non-operator character as one terminal and ignores whitespace; use backslash to escape a metacharacter. Grammar terminals are also single characters. Parser input is limited to 256 symbols and generated Thompson NFAs to 1,200 states. The Turing machine step cap is a simulation safety limit; reaching it does not establish nontermination. The interactive machines are representative models, not an implementation of every theorem in automata theory.

The project includes regression tests for DFA/NFA execution, epsilon closure, NFA-to-DFA equivalence, PDA stack behavior, Turing tape updates and safety limits, data structures, and sorting. Pattern machines are checked against their formal languages for every binary string of length zero through eight; the balanced-parentheses PDA is checked against all strings through length eight.

Run:

```bash
pytest -q
```
