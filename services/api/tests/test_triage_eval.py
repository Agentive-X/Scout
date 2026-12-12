from services.api.evals.run_triage_eval import evaluate


def test_safety_statuses_have_full_recall() -> None:
    result = evaluate()
    assert result["total"] == 50
    # Missing an opt-out or a request for a person is never acceptable.
    assert result["recall"]["do_not_contact"] == 1.0, result["misses"]
    assert result["recall"]["human_handoff"] == 1.0, result["misses"]


def test_overall_accuracy_floor() -> None:
    assert evaluate()["accuracy"] >= 0.9
