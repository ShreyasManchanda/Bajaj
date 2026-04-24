from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, field_validator
from typing import Any, Dict, List

from graph_logic import analyze_hierarchies, build_summary, normalize_edges

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_ALLOWED_ENTRIES = 100
USER_ID = "shreyasmanchanda_24022006"
EMAIL_ID = "sm3680@srmist.edu.in"
ROLL_NUMBER = "RA2311003011185"


class RequestBody(BaseModel):
    data: List[str]

    @field_validator("data")
    @classmethod
    def validate_data_array(cls, value: List[str]) -> List[str]:
        if not isinstance(value, list):
            raise ValueError("data must be an array")
        if len(value) > MAX_ALLOWED_ENTRIES:
            raise ValueError(f"data accepts up to {MAX_ALLOWED_ENTRIES} entries")
        return value


# ── Main endpoint ────────────────────────────────────────────────────────────

@app.post("/bfhl")
def bfhl(body: RequestBody) -> Dict[str, Any]:
    try:
        children_by_parent, child_nodes, all_nodes, invalid_entries, duplicate_edges = normalize_edges(body.data)
        hierarchies = analyze_hierarchies(children_by_parent, child_nodes, all_nodes)
        summary = build_summary(hierarchies)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "user_id": USER_ID,
        "email_id": EMAIL_ID,
        "college_roll_number": ROLL_NUMBER,
        "hierarchies": hierarchies,
        "invalid_entries": invalid_entries,
        "duplicate_edges": duplicate_edges,
        "summary": summary,
    }


# ── Serve frontend ───────────────────────────────────────────────────────────
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")