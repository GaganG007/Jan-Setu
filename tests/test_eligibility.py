from app.services.eligibility import evaluate

def test_matching_rule():
    scheme = {"criteria": [{"field": "state", "op": "eq", "value": "Karnataka", "label": "State"}]}
    assert evaluate({"state": "Karnataka"}, scheme)["status"] == "potential_match"

def test_failed_rule():
    scheme = {"criteria": [{"field": "state", "op": "eq", "value": "Karnataka"}]}
    assert evaluate({"state": "Maharashtra"}, scheme)["status"] == "not_matched"

def test_missing_rule_is_unknown():
    scheme = {"criteria": [{"field": "state", "op": "eq", "value": "Karnataka"}]}
    assert evaluate({}, scheme)["status"] == "needs_information"

def test_unverified_catalogue_needs_review():
    assert evaluate({}, {"criteria": []})["status"] == "needs_review"
