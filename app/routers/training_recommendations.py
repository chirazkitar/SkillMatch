from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.training_recommender import recommend_trainings
from app.schemas.schemas import TrainingRecommendationResponse


router = APIRouter(
    prefix="/training-recommendations",
    tags=["Training Recommendations"]
)


@router.get(
    "/employee/{employee_id}/role/{role_id}",
    response_model=TrainingRecommendationResponse
)
def get_training_recommendations(
    employee_id: int,
    role_id: int,
    db: Session = Depends(get_db)
):

    result, error = recommend_trainings(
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