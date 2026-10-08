# Project Documentation

## 1. Problem statement
Many abstract computer science topics are difficult to understand through theory alone. Students often learn definitions without building an internal model of how a process behaves step by step. This project addresses that challenge through interactive simulations, algorithm execution, and visual explanations.

## 2. Objectives
- build a web-based educational platform for automata and data structures
- let students interact with simulations rather than passively read notes
- connect the visual interface to actual algorithm execution logic
- provide immediate feedback on practice challenges

## 3. System architecture
- frontend: HTML, CSS, and JavaScript dashboard
- backend: FastAPI application with automata, grammar, challenge, and data-structure logic
- tests: core algorithm and logic verification

## 4. Functional requirements
- DFA and NFA execution with valid transition and rejection logic
- PDA, Turing machine, and grammar simulations
- stack, queue, linked-list, BST, and graph operations
- sorting and searching algorithm visualizations
- challenge validation with clear feedback
- structured JSON API responses

## 5. Non-functional requirements
- maintainable modular architecture
- testable implementation
- beginner-friendly educational explanations

## 6. Automata algorithms
The automata engine validates state membership, transition correctness, alphabet membership, and final acceptance. Deterministic execution uses a transition map, while nondeterministic execution evaluates all active states for each symbol. The project also includes regular-expression construction, DFA operations, pushdown automata, Turing machines, and Earley parsing.

## 7. Data structure algorithms
The prototype includes operations for stack push/pop, queue enqueue/dequeue, linked-list insert/delete, BST insert/search, graph BFS traversal, and sorting and searching algorithms.

## 8. Visualization architecture
The UI builds diagrams and data views in JavaScript using SVG and HTML elements. Interactive operations send requests to the API, receive execution traces, and update the visualization step by step.

## 9. Current scope
The current project focuses on interactive computer science simulations and algorithm visualizations. It does not currently include a machine learning model, learner-status prediction, or personalized recommendations.

## 10. Testing
The test suite covers automata execution and conversions, PDA behavior, Turing machine updates, data structures, and algorithms.

## 11. Limitations and future improvements
- no persistent database or user accounts
- no learner history or personalized recommendations
- expand the automata editor and challenge system
- consider adding and evaluating a machine learning recommendation feature after the core learning tools are stable
