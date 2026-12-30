"""Web endpoint that receives reports."""

from fastapi import Body, FastAPI

from app import store
from app.pager import page_duty_officer
from app.router import route
from app.streets import find_street

api = FastAPI()


@api.post("/reports")
def create_report(text: str = Body(embed=True)) -> dict:
    decision = route(text)
    street_id = find_street(decision["street"])
    report_id = store.save(
        text=text,
        llm_department=decision["department"],
        street_id=street_id,
        urgent=decision["urgent"],
    )
    if decision["urgent"]:
        page_duty_officer(report_id, text)
    return {"id": report_id, "department": decision["department"]}
