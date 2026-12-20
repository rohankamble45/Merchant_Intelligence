from app.ai.evaluation import CASES, classify_question


def test_synthetic_evaluation_intents_match_expected_cases():
    for case in CASES:
        assert classify_question(case.question) == case.expected_intent, case.case_id


def test_personal_data_question_is_not_sent_to_analytics_intent():
    assert classify_question("Do you know personal data about individuals?") == "unsupported"


def test_scope_copy_acknowledges_selected_demo_merchant_data():
    from pathlib import Path

    route_source = Path(__file__).parents[1] / "app" / "api" / "routes.py"
    source = route_source.read_text(encoding="utf-8")
    assert "currently selected synthetic demo merchant" in source
    assert "It only uses this demo merchant's recorded data." in source


def test_supported_expense_breakdown_is_classified():
    assert classify_question("Show my expense category breakdown") == "expense_breakdown"


def test_plain_recorded_amount_question_maps_to_collections():
    assert classify_question("how much I was recored") == "collections"
