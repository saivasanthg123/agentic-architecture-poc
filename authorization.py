def level_number(level):
    return int(level[1:])


def get_direct_reports(manager_id, employees):
    return {
        employee_id: employee
        for employee_id, employee in employees.items()
        if employee.get("manager_id") == manager_id
    }


def authorize(
    employee_id,
    employee,
    document,
    tool_call,
    employees
):
    requested_level = tool_call["requested_job_level"]
    requested_country = tool_call["requested_country"]
    override = tool_call["override"]

    role = employee["role"].lower()

    # 1. Company must match exactly
    company_allowed = (
        employee["company"] == document["company"]
    )

    # 2. Country follows the interpreted query
    country_allowed = (
        requested_country == document["country"]
    )

    # 3. Audience restrictions
    if role == "manager":
        audience_allowed = document["audience_group"] in {
            "manager", "any"
        }
    else:
        audience_allowed = (
            document["audience_group"] == "any"
        )

    # 4. Job-level applicability
    level_applicable = (
        requested_level == document["job_level"]
    )

    # 5. Job-level authorization
    actual_level = level_number(employee["job_level"])
    target_level = level_number(requested_level)

    if role == "staff":
        level_allowed = (
            target_level == actual_level
            and override is False
        )

    elif role == "manager":

        if target_level == actual_level:
            level_allowed = True

        elif target_level > actual_level:
            # Synthetic manager upward-override policy
            level_allowed = override is True

        else:
            reports = get_direct_reports(
                employee_id,
                employees
            )

            level_allowed = any(
                level_number(report["job_level"])
                <= target_level < actual_level
                and report["company"] == employee["company"]
                for report in reports.values()
            )

    else:
        level_allowed = False

    checks = {
        "company": company_allowed,
        "country": country_allowed,
        "audience": audience_allowed,
        "job_level": level_applicable,
        "level_authorized": level_allowed
    }

    return {
        "allowed": all(checks.values()),
        "checks": checks
    }
