import re


def interpret_query(query, employee):
    """
    Mock LLM orchestrator.

    Identifies whether the employee is asking about
    their own job level or another job level.
    """

    match = re.search(r"\bL\d+\b", query, re.IGNORECASE)

    if match:
        requested_level = match.group().upper()
    else:
        requested_level = employee["job_level"]

    override = requested_level != employee["job_level"]

    return {
        "tool": "search_policy",
        "query": query,
        "requested_job_level": requested_level,
        "override": override
    }
