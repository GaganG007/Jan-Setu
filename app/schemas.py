from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

class CitizenProfile(BaseModel):
    age: int | None = Field(default=None, ge=0, le=120)
    state: str | None = None
    occupation: str | None = None
    secondary_categories: list[str] = Field(default_factory=list)
    education_level: str | None = None
    annual_family_income: float | None = Field(default=None, ge=0)
    monthly_income: float | None = Field(default=None, ge=0)
    social_category: str | None = None
    economic_category: str | None = None
    class12_top_percentile: bool | None = None
    regular_course: bool | None = None
    diploma_course: bool | None = None
    post_class12_gap: bool | None = None
    other_scholarship: bool | None = None
    course_after_class12: bool | None = None
    full_time_course: bool | None = None
    institution_notified: bool | None = None
    admission_via_cap: bool | None = None
    family_beneficiaries: int | None = Field(default=None, ge=0)
    previous_semester_attendance: float | None = Field(default=None, ge=0, le=100)
    education_gap_years: float | None = Field(default=None, ge=0)
    institution_type: str | None = None
    landholding_farmer_family: bool | None = None
    institutional_landholder: bool | None = None
    income_tax_payer: bool | None = None
    constitutional_post_holder: bool | None = None
    government_employee_excluded: bool | None = None
    professional_practice_excluded: bool | None = None
    crop_in_notified_list: bool | None = None
    area_notified: bool | None = None
    insurable_interest: bool | None = None
    cultivation_document_available: bool | None = None
    farmer_type: str | None = None
    agricultural_activity: bool | None = None
    cultivable_land_verified: bool | None = None
    project_new: bool | None = None
    new_enterprise: bool | None = None
    prior_government_subsidy: bool | None = None
    project_type: str | None = None
    project_cost: float | None = Field(default=None, ge=0)
    micro_enterprise: bool | None = None
    non_corporate_enterprise: bool | None = None
    income_generating_activity: bool | None = None
    business_activity_type: str | None = None
    education_class8: bool | None = None
    street_vendor: bool | None = None
    certificate_of_vending: bool | None = None
    ulb_survey_identified: bool | None = None
    rural_resident: bool | None = None
    poor_household_identified: bool | None = None
    special_group: bool | None = None
    indian_national: bool | None = None
    job_role_eligible: bool | None = None
    unemployed: bool | None = None
    establishment_covered: bool | None = None
    existing_epf_member: bool | None = None
    establishment_covered_esic: bool | None = None
    monthly_wages: float | None = Field(default=None, ge=0)
    disability: bool | None = None
    bpl_household: bool | None = None
    age_related_disability: bool | None = None
    senior_income_eligible: bool | None = None
    other_pension: bool | None = None
    occupational_group: str | None = None
    vendor_identification: bool | None = None
    covered_by_epfo_esic_nps: bool | None = None
    unorganised_worker: bool | None = None

    model_config = ConfigDict(extra="allow")

class MatchRequest(BaseModel):
    profile: CitizenProfile

class ReadinessRequest(BaseModel):
    scheme_id: str
    profile: CitizenProfile | None = None

class AssistantRequest(BaseModel):
    query: str = Field(min_length=2, max_length=1500)
    language: Literal["en", "kn", "hi"] = "en"
    scheme_id: str | None = None

class NationalAssistantRequest(BaseModel):
    query: str = Field(min_length=2, max_length=1500)
    language: Literal["en", "kn", "hi"] = "en"
    region_id: str | None = Field(default=None, max_length=80)
    district_id: str | None = Field(default=None, max_length=100)


class VerificationUpdate(BaseModel):
    status: Literal["draft", "pending_verification", "verified", "outdated", "archived", "manual_review"]
    reviewer_note: str = Field(default="", max_length=2000)
    evidence_url: str | None = None
