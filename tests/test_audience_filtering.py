from app.main import applicable_to_profile, SCHEMES
from app.services.eligibility import evaluate

def test_farmer_only_sees_farmer_schemes():
    profile = {"state": "Karnataka", "occupation": "farmer"}
    results = [s for s in SCHEMES if applicable_to_profile(profile, s)]
    assert results
    assert all("farmer" in s["audiences"] for s in results)
    assert all(s["id"] == "central-pmkisan" for s in results)

def test_student_does_not_see_farmer_schemes():
    profile = {"state": "Karnataka", "occupation": "student"}
    results = [s for s in SCHEMES if applicable_to_profile(profile, s)]
    assert results
    assert all("student" in s["audiences"] for s in results)
    assert all(s["id"] != "central-pmkisan" for s in results)

def test_state_specific_scheme_is_filtered_by_state():
    profile = {"state": "Karnataka", "occupation": "student"}
    results = [s for s in SCHEMES if applicable_to_profile(profile, s)]
    ids = {s["id"] for s in results}
    assert "kar-ssp" in ids
    assert "mah-mahadbt" not in ids
    assert "hp-nsp" not in ids

def test_farmer_missing_land_gets_needs_information():
    scheme = next(s for s in SCHEMES if s["id"] == "central-pmkisan")
    result = evaluate({"occupation": "farmer"}, scheme)
    assert result["status"] == "needs_information"

def test_farmer_without_cultivable_land_fails_preliminary_rule():
    scheme = next(s for s in SCHEMES if s["id"] == "central-pmkisan")
    result = evaluate({"occupation": "farmer", "cultivable_land": "no"}, scheme)
    assert result["status"] == "not_matched"

def test_farmer_with_cultivable_land_is_only_a_potential_match():
    scheme = next(s for s in SCHEMES if s["id"] == "central-pmkisan")
    result = evaluate({"occupation": "farmer", "cultivable_land": "yes"}, scheme)
    assert result["status"] == "potential_match"
