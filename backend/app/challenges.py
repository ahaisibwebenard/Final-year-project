"""Challenge evaluation for automata and algorithm learning tasks."""

from __future__ import annotations

from typing import Any, Dict, List

CHALLENGE_LIBRARY: Dict[str, Dict[str, Any]] = {
    "ending_in_01": {
        "title": "Binary strings ending in 01",
        "description": "Accept strings that end with the substring 01.",
        "validator": lambda value: isinstance(value, str) and value.endswith("01") and value != "",
        "explanation": "A correct solution accepts strings whose last two bits are 01, and rejects strings that do not end with that pattern.",
    },
    "contains_101": {
        "title": "Strings containing 101",
        "description": "Accept strings that contain the substring 101 anywhere in the input.",
        "validator": lambda value: isinstance(value, str) and "101" in value,
        "explanation": "The automaton should track whether the pattern 101 has been seen at any point in the input.",
    },
    "even_ones": {
        "title": "Even number of 1s",
        "description": "Accept strings with an even number of 1s.",
        "validator": lambda value: isinstance(value, str) and value.count("1") % 2 == 0,
        "explanation": "This challenge is solved by keeping track of parity: odd count of 1s means reject, even count means accept.",
    },
}


def evaluate_challenge(challenge_id: str, student_answer: str) -> Dict[str, Any]:
    """Evaluate a student answer against a known puzzle definition."""
    challenge = CHALLENGE_LIBRARY.get(challenge_id)
    if challenge is None:
        raise ValueError(f"Challenge '{challenge_id}' is not available.")

    is_correct = bool(challenge["validator"](student_answer))
    return {
        "challenge_id": challenge_id,
        "title": challenge["title"],
        "description": challenge["description"],
        "student_answer": student_answer,
        "is_correct": is_correct,
        "explanation": challenge["explanation"],
        "feedback": "Correct: the string matches the required pattern." if is_correct else "Incorrect: the string does not match the required property for this challenge.",
    }
