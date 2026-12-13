from app.main import SCHEMES, _is_applicable
from app.services.eligibility import evaluate

def test_six_category_demo_profiles_all_have_relevant_schemes():
    demo_profiles = [
        {"state":"Karnataka","occupation":"student"},
        {"state":"Karnataka","occupation":"farmer"},
        {"state":"Maharashtra","occupation":"self_employed"},
        {"state":"Maharashtra","occupation":"unemployed"},
        {"state":"Karnataka","occupation":"employed"},
        {"state":"Karnataka","occupation":"senior_citizen"},
    ]
    for profile in demo_profiles:
        matched = [scheme for scheme in SCHEMES if _is_applicable(profile, scheme)]
        assert 2 <= len(matched) <= 3
        assert all(
            profile["occupation"] in scheme["audiences"]
            and (scheme["state"] == "All India" or scheme["state"] == profile["state"])
            for scheme in matched
        )

def test_secondary_category_finds_both_primary_and_secondary_schemes():
    profile = {
        "state":"Karnataka",
        "occupation":"student",
        "secondary_categories":["farmer"]
    }
    matched_ids = {scheme["id"] for scheme in SCHEMES if _is_applicable(profile, scheme)}
    assert "student-top-class-sc" in matched_ids
    assert "farmer-pm-kisan" in matched_ids

def test_esic_allows_higher_wage_ceiling_when_disability_is_true():
    scheme = next(item for item in SCHEMES if item["id"] == "employed-esic")
    result = evaluate({
        "establishment_covered_esic":True,
        "monthly_wages":24000,
        "disability":True
    }, scheme)
    assert result["status"] == "potential_match"

def test_esic_requires_disability_information_between_the_two_thresholds():
    scheme = next(item for item in SCHEMES if item["id"] == "employed-esic")
    result = evaluate({
        "establishment_covered_esic":True,
        "monthly_wages":24000
    }, scheme)
    assert result["status"] == "needs_information"

def test_esic_does_not_apply_higher_ceiling_when_disability_is_false():
    scheme = next(item for item in SCHEMES if item["id"] == "employed-esic")
    result = evaluate({
        "establishment_covered_esic":True,
        "monthly_wages":24000,
        "disability":False
    }, scheme)
    assert result["status"] == "not_matched"

def test_mudra_requires_micro_non_corporate_income_generating_unit():
    scheme = next(item for item in SCHEMES if item["id"] == "self-pmmy")
    result = evaluate({
        "micro_enterprise":True,
        "non_corporate_enterprise":True,
        "income_generating_activity":True,
        "business_activity_type":"trading"
    }, scheme)
    assert result["status"] == "potential_match"

def test_ayushman_vay_vandana_age_threshold():
    scheme = next(item for item in SCHEMES if item["id"] == "senior-ayushman-vay-vandana")
    assert evaluate({"age":70,"indian_national":True}, scheme)["status"] == "potential_match"
    assert evaluate({"age":69,"indian_national":True}, scheme)["status"] == "not_matched"

def test_pm_sym_needs_manual_review_even_if_profile_checks_match():
    scheme = next(item for item in SCHEMES if item["id"] == "worker-pm-sym")
    result = evaluate({
        "unorganised_worker":True,
        "age":35,
        "monthly_income":10000,
        "covered_by_epfo_esic_nps":False,
        "income_tax_payer":False
    }, scheme)
    assert result["status"] == "needs_review"

def test_existing_epf_member_can_match_above_new_joiner_wage_ceiling():
    scheme = next(item for item in SCHEMES if item["id"] == "employed-epf")
    result = evaluate({
        "establishment_covered":True,
        "monthly_wages":32000,
        "existing_epf_member":True
    }, scheme)
    assert result["status"] == "potential_match"

def test_epf_membership_is_unknown_when_existing_membership_and_wages_are_missing_or_over_limit():
    scheme = next(item for item in SCHEMES if item["id"] == "employed-epf")
    result = evaluate({
        "establishment_covered":True,
        "monthly_wages":32000
    }, scheme)
    assert result["status"] == "needs_information"
