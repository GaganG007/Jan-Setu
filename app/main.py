import json
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from app.services.eligibility import evaluate

ROOT = Path(__file__).resolve().parent
with (ROOT / "data" / "schemes.json").open(encoding="utf-8") as f:
    SCHEMES = json.load(f)

app = FastAPI(title="JanSethu", version="1.0.0")
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")
templates = Jinja2Templates(directory=str(ROOT / "templates"))

class Profile(BaseModel):
    age: int | None = Field(default=None, ge=0, le=120)
    state: str | None = None
    occupation: str | None = None
    education: str | None = None

class MatchRequest(BaseModel):
    profile: Profile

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
    results = []
    profile = payload.profile.model_dump()
    for scheme in SCHEMES:
        result = evaluate(profile, scheme)
        results.append({"scheme": scheme, "eligibility": result})
    order = {"potential_match": 0, "needs_information": 1, "needs_review": 2, "not_matched": 3}
    results.sort(key=lambda x: (order.get(x["eligibility"]["status"], 9), -x["eligibility"]["score"]))
    return {"results": results}

@app.get("/api/schemes/{scheme_id}")
async def scheme_detail(scheme_id: str):
    from fastapi import HTTPException
    for scheme in SCHEMES:
        if scheme["id"] == scheme_id:
            return scheme
    raise HTTPException(status_code=404, detail="Scheme not found")
