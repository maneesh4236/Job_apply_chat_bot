def classify_question(question: str) -> str:
    q = question.lower()

    if "how many years" in q or "total experience" in q:
        return "total_experience"

    if "experience in" in q:
        return "skill_experience"

    if q.startswith("do you") or q.startswith("have you"):
        return "yes_no"

    if "salary" in q or "ctc" in q:
        return "salary"

    if "notice" in q:
        return "notice"

    return "general"