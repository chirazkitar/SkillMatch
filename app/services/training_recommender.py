from app.models import Training
from app.services.skill_gap_analyzer import analyze_skill_gaps


def recommend_trainings(db, employee_id: int, role_id: int):

    # Step 1: Analyze employee skill gaps
    gap_result, error = analyze_skill_gaps(
        db,
        employee_id,
        role_id
    )

    if error:
        return None, error

    recommendations = []
    total_recommended_trainings = 0

    # Step 2: Process skills with gaps
    for gap in gap_result["skill_gaps"]:

        if gap["gap"] == 0:
            continue

        # Step 3: Find suitable trainings
        trainings = (
            db.query(Training)
            .filter(
                Training.skill_id == gap["skill_id"],
                Training.target_level >= gap["required_level"]
            )
            .order_by(Training.duration_hours.asc())
            .all()
        )

        recommended_trainings = []

        for training in trainings:

            recommended_trainings.append({
                "training_id": training.id,
                "title": training.title,
                "description": training.description,
                "target_level": training.target_level,
                "duration_hours": training.duration_hours,
                "provider": training.provider,
                "url": training.url
            })

        total_recommended_trainings += len(recommended_trainings)

        recommendations.append({
            "skill_id": gap["skill_id"],
            "skill_name": gap["skill_name"],
            "current_level": gap["current_level"],
            "required_level": gap["required_level"],
            "gap": gap["gap"],
            "priority": gap["priority"],
            "recommended_trainings": recommended_trainings
        })

    # Step 4: Return recommendations
    return {
        "employee_id": gap_result["employee_id"],
        "employee_name": gap_result["employee_name"],
        "role_id": gap_result["role_id"],
        "role_title": gap_result["role_title"],
        "total_skills_with_gaps": len(recommendations),
        "total_recommended_trainings": total_recommended_trainings,
        "recommendations": recommendations
    }, None