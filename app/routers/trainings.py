from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Training, Skill
from app.schemas.schemas import (
    TrainingCreate,
    TrainingUpdate,
    TrainingResponse
)

router = APIRouter(
    prefix="/trainings",
    tags=["Training Management"]
)


# GET: Retrieve all trainings
@router.get("/", response_model=list[TrainingResponse])
def get_trainings(db: Session = Depends(get_db)):

    return db.query(Training).all()


# GET: Retrieve one training
@router.get("/{training_id}", response_model=TrainingResponse)
def get_training(training_id: int, db: Session = Depends(get_db)):

    training = db.query(Training).filter(
        Training.id == training_id
    ).first()

    if not training:
        raise HTTPException(
            status_code=404,
            detail="Training not found"
        )

    return training


# GET: Retrieve trainings by skill
@router.get(
    "/skill/{skill_id}",
    response_model=list[TrainingResponse]
)
def get_trainings_by_skill(
    skill_id: int,
    db: Session = Depends(get_db)
):

    skill = db.query(Skill).filter(
        Skill.id == skill_id
    ).first()

    if not skill:
        raise HTTPException(
            status_code=404,
            detail="Skill not found"
        )

    return db.query(Training).filter(
        Training.skill_id == skill_id
    ).all()


# POST: Create a training
@router.post("/", response_model=TrainingResponse, status_code=201)
def create_training(
    training_data: TrainingCreate,
    db: Session = Depends(get_db)
):

    skill = db.query(Skill).filter(
        Skill.id == training_data.skill_id
    ).first()

    if not skill:
        raise HTTPException(
            status_code=404,
            detail="Skill not found"
        )

    training = Training(**training_data.model_dump())

    db.add(training)
    db.commit()
    db.refresh(training)

    return training


# PUT: Update a training
@router.put("/{training_id}", response_model=TrainingResponse)
def update_training(
    training_id: int,
    training_data: TrainingUpdate,
    db: Session = Depends(get_db)
):

    training = db.query(Training).filter(
        Training.id == training_id
    ).first()

    if not training:
        raise HTTPException(
            status_code=404,
            detail="Training not found"
        )

    update_data = training_data.model_dump(exclude_unset=True)

    if "skill_id" in update_data:
        skill = db.query(Skill).filter(
            Skill.id == update_data["skill_id"]
        ).first()

        if not skill:
            raise HTTPException(
                status_code=404,
                detail="Skill not found"
            )

    for key, value in update_data.items():
        setattr(training, key, value)

    db.commit()
    db.refresh(training)

    return training


# DELETE: Delete a training
@router.delete("/{training_id}")
def delete_training(
    training_id: int,
    db: Session = Depends(get_db)
):

    training = db.query(Training).filter(
        Training.id == training_id
    ).first()

    if not training:
        raise HTTPException(
            status_code=404,
            detail="Training not found"
        )

    db.delete(training)
    db.commit()

    return {
        "message": "Training deleted successfully"
    }