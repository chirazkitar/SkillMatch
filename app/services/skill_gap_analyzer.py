from app.models import Employee, Role, EmployeeSkill, RoleSkill, Skill


def analyze_skill_gaps(db, employee_id: int, role_id: int):

    # 1. Check employee
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        return None, "Employee not found"

    # 2. Check role
    role = db.query(Role).filter(
        Role.id == role_id
    ).first()

    if not role:
        return None, "Role not found"

    # 3. Get employee skills
    employee_skills = db.query(
        EmployeeSkill, Skill
    ).join(
        Skill,
        EmployeeSkill.skill_id == Skill.id
    ).filter(
        EmployeeSkill.employee_id == employee_id
    ).all()

    # Create skill dictionary
    employee_skill_map = {
        skill.id: association.level
        for association, skill in employee_skills
    }

    # 4. Get required role skills
    role_skills = db.query(
        RoleSkill, Skill
    ).join(
        Skill,
        RoleSkill.skill_id == Skill.id
    ).filter(
        RoleSkill.role_id == role_id
    ).all()

    if not role_skills:
        return None, "This role has no required skills"

    skill_gaps = []

    total_gaps = 0
    high_priority = 0
    medium_priority = 0
    matched_count = 0

    # 5. Analyze each required skill
    for association, skill in role_skills:

        required_level = association.required_level

        current_level = employee_skill_map.get(
            skill.id, 0
        )

        gap = max(required_level - current_level, 0)

        if gap == 0:
            status = "matched"
            priority = "none"
            matched_count += 1

        elif gap >= 2:
            status = "insufficient" if current_level > 0 else "missing"
            priority = "high"
            high_priority += 1

        else:
            status = "insufficient" if current_level > 0 else "missing"
            priority = "medium"
            medium_priority += 1

        if gap > 0:
            total_gaps += 1

        skill_gaps.append({
            "skill_id": skill.id,
            "skill_name": skill.name,
            "category": skill.category,
            "current_level": current_level,
            "required_level": required_level,
            "gap": gap,
            "status": status,
            "priority": priority
        })

    # 6. Calculate gap summary
    total_required = len(role_skills)

    gap_percentage = round(
        (total_gaps / total_required) * 100, 2
    )

    return {
        "employee_id": employee.id,
        "employee_name": employee.full_name,
        "role_id": role.id,
        "role_title": role.title,
        "total_required_skills": total_required,
        "matched_skills_count": matched_count,
        "skills_to_improve_count": total_gaps,
        "high_priority_count": high_priority,
        "medium_priority_count": medium_priority,
        "gap_percentage": gap_percentage,
        "skill_gaps": skill_gaps
    }, None
