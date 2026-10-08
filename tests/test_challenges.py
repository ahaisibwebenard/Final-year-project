from backend.app.challenges import evaluate_challenge


def test_challenge_ending_in_01():
    result = evaluate_challenge("ending_in_01", "1101")
    assert result["is_correct"] is True


def test_challenge_even_number_of_ones():
    result = evaluate_challenge("even_ones", "1010")
    assert result["is_correct"] is True


def test_challenge_rejects_wrong_string():
    result = evaluate_challenge("ending_in_01", "1010")
    assert result["is_correct"] is False
