
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.skill_gap_analyzer import analyze_skill_gaps
from app.schemas.schemas import SkillGapResponse


router = APIRouter(
    prefix="/skill-gaps",
    tags=["Skill Gap Analysis"]
)


@router.get(
    "/employee/{employee_id}/role/{role_id}",
    response_model=SkillGapResponse
)
def get_skill_gaps(
    employee_id: int,
    role_id: int,
    db: Session = Depends(get_db)
):

    result, error = analyze_skill_gaps(
        db,
        employee_id,
        role_id
    )

    if error:

        if error in ["Employee not found", "Role not found"]:
            raise HTTPException(
                status_code=404,
                detail=error
            )

        raise HTTPException(
            status_code=400,
            detail=error
        )

    return result
