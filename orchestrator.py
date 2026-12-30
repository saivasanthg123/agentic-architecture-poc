import re

VALID_LEVELS = {"L5", "L6", "L7"}
VALID_COUNTRIES = {"norway", "india", "poland"}


def interpret_query(query, employee):
    text = query.lower()

    # Extract requested job level
    match = re.search(r"\bL[567]\b", query, re.IGNORECASE)

    requested_level = (
        match.group().upper()
        if match
        else employee["job_level"]
    )

    # Extract country or default to employee country
    requested_country = employee["country"]

    for country in VALID_COUNTRIES:
        if re.search(rf"\b{country}\b", text):
            requested_country = country
            break

    # Detect direct-report query
    report_query = any(
        phrase in text
        for phrase in [
            "direct report",
            "my report",
            "team member"
        ]
    )

    actual_level = int(employee["job_level"][1:])
    target_level = int(requested_level[1:])

    # Override means requesting above own level
    override = target_level > actual_level

    return {
        "tool": "search_policy",
        "query": query,
        "requested_job_level": requested_level,
        "requested_country": requested_country,
        "report_query": report_query,
        "override": override
    }
