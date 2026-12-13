from app.main import SCHEMES, _is_applicable
from app.services.eligibility import evaluate

def test_all_six_occupations_have_catalogue_coverage():
    expected = {"student", "farmer", "self_employed", "unemployed", "employed", "senior_citizen"}
    covered = {audience for scheme in SCHEMES for audience in scheme["audiences"]}
    assert expected <= covered

def test_farmer_only_sees_farmer_programmes_for_selected_state():
    profile = {"state": "Karnataka", "occupation": "farmer"}
    results = [scheme for scheme in SCHEMES if _is_applicable(profile, scheme)]
    assert results
    assert all("farmer" in scheme["audiences"] for scheme in results)
    assert not any(scheme["id"] == "farmer-telangana-rythu-bharosa" for scheme in results)

def test_student_does_not_see_farmer_or_other_state_schemes():
    profile = {"state": "Karnataka", "occupation": "student"}
    results = [scheme for scheme in SCHEMES if _is_applicable(profile, scheme)]
    ids = {scheme["id"] for scheme in results}
    assert "farmer-pm-kisan" not in ids
    assert "student-maha-rajarshi-ebc" not in ids
    assert "senior-karnataka-sandhya" not in ids
    assert "student-top-class-sc" in ids

def test_maharashtra_student_sees_state_specific_and_central_records():
    profile = {"state": "Maharashtra", "occupation": "student"}
    ids = {scheme["id"] for scheme in SCHEMES if _is_applicable(profile, scheme)}
    assert "student-maha-rajarshi-ebc" in ids
    assert "student-top-class-sc" in ids

def test_verified_scheme_does_not_claim_match_when_required_data_missing():
    scheme = next(s for s in SCHEMES if s["id"] == "farmer-pm-kisan")
    result = evaluate({"occupation": "farmer"}, scheme)
    assert result["status"] == "needs_information"

def test_explicit_exclusion_fails_pm_kisan_preliminary_check():
    scheme = next(s for s in SCHEMES if s["id"] == "farmer-pm-kisan")
    profile = {
        "landholding_farmer_family": True,
        "institutional_landholder": False,
        "income_tax_payer": True,
        "constitutional_post_holder": False,
        "government_employee_excluded": False,
        "professional_practice_excluded": False
    }
    assert evaluate(profile, scheme)["status"] == "not_matched"

def test_manual_review_record_cannot_be_potential_match():
    scheme = next(s for s in SCHEMES if s["id"] == "farmer-pmfby")
    profile = {
        "crop_in_notified_list": True,
        "area_notified": True,
        "insurable_interest": True,
        "cultivation_document_available": True
    }
    assert evaluate(profile, scheme)["status"] == "needs_review"
