import re

def rule_engine(q_type, question, context):

    if q_type == "total_experience":
        match = re.search(r"(\d+)\s+years", context.lower())
        if match:
            return f"{match.group(1)} years"
        return "1 year"

    if q_type == "skill_experience":
        if "aws" in question.lower():
            if "aws" not in context.lower():
                return "No"
            return "1 year"

    if q_type == "yes_no":
        return "Yes"

    if q_type == "salary":
        return "8 LPA"

    if q_type == "notice":
        return "Immediate"

    return None