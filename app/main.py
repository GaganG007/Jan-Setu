import json
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from app.services.eligibility import evaluate

ROOT = Path(__file__).resolve().parent
with (ROOT / "data" / "schemes.json").open(encoding="utf-8") as f:
    SCHEMES = json.load(f)

app = FastAPI(title="JanSethu", version="1.1.0")
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")
templates = Jinja2Templates(directory=str(ROOT / "templates"))

class Profile(BaseModel):
    age: int | None = Field(default=None, ge=0, le=120)
    state: str | None = None
    occupation: str | None = None
    education: str | None = None
    cultivable_land: str | None = None

class MatchRequest(BaseModel):
    profile: Profile

def applicable_to_profile(profile: dict, scheme: dict) -> bool:
    """Filter by intended audience and geography before evaluating eligibility."""
    occupation = (profile.get("occupation") or "").strip().casefold()
    state = (profile.get("state") or "").strip().casefold()
    audiences = [str(value).strip().casefold() for value in scheme.get("audiences", [])]
    scheme_state = str(scheme.get("state", "")).strip().casefold()

    if not occupation or not state or occupation not in audiences:
        return False

    is_national = scheme_state in {"all india", "india", "central"}
    return is_national or scheme_state == state

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={})

@app.get("/health")
async def health():
    return {"status": "ok", "schemes": len(SCHEMES)}

@app.get("/api/schemes")
async def schemes():
    return {"schemes": SCHEMES}

@app.post("/api/match")
async def match(payload: MatchRequest):
    profile = payload.profile.model_dump()
    if not profile.get("state") or not profile.get("occupation"):
        return {"results": [], "message_key": "complete_profile", "applicable_count": 0}

    applicable = [scheme for scheme in SCHEMES if applicable_to_profile(profile, scheme)]
    results = []
    for scheme in applicable:
        eligibility = evaluate(profile, scheme)
        # Show possible matches and cases needing more information. Do not clutter
        # the results with schemes that the submitted profile definitively fails.
        if eligibility["status"] != "not_matched":
            results.append({"scheme": scheme, "eligibility": eligibility})

    order = {"potential_match": 0, "needs_information": 1, "needs_review": 2}
    results.sort(key=lambda item: (order.get(item["eligibility"]["status"], 9), -item["eligibility"]["score"]))

    if not applicable:
        message_key = "no_catalogue"
    elif not results:
        message_key = "no_potential_matches"
    else:
        message_key = "results_intro"

    return {
        "results": results,
        "message_key": message_key,
        "applicable_count": len(applicable)
    }

@app.get("/api/schemes/{scheme_id}")
async def scheme_detail(scheme_id: str):
    for scheme in SCHEMES:
        if scheme["id"] == scheme_id:
            return scheme
    raise HTTPException(status_code=404, detail="Scheme not found")
