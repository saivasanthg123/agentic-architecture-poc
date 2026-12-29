def matches(actual, policy):
    """
    'any' in document metadata matches every actual value.
    """
    return policy == "any" or actual == policy


def authorize(employee, document, requested_level):
    """
    Evaluate access using trusted employee attributes
    and document metadata.
    """

    checks = {
        "audience": matches(
            employee["audience_group"],
            document["audience_group"]
        ),

        "company": matches(
            employee["company"],
            document["company"]
        ),

        "country": (
            employee["country"] == document["country"]
        ),

        "job_level": matches(
            requested_level,
            document["job_level"]
        )
    }

    return {
        "allowed": all(checks.values()),
        "checks": checks
    }
