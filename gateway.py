from retrieval import retrieve

REGISTERED_TOOLS = {"search_policy"}


def execute_tool(tool_call, employee_id, employees):

    if tool_call.get("tool") not in REGISTERED_TOOLS:
        raise ValueError("Unregistered tool")

    employee = employees.get(employee_id)

    if not employee:
        raise ValueError("Unknown employee")

    requested_level = tool_call["requested_job_level"]

    if requested_level not in {"L5", "L6", "L7"}:
        raise ValueError("Invalid job level")

    requested_country = tool_call["requested_country"]

    if requested_country not in {
        "norway", "india", "poland"
    }:
        raise ValueError("Invalid country")

    if type(tool_call.get("override")) is not bool:
        raise ValueError("Override must be boolean")

    expected_override = (
        int(requested_level[1:])
        > int(employee["job_level"][1:])
    )

    if tool_call["override"] != expected_override:
        raise ValueError("Override mismatch")

    return retrieve(
        tool_call,
        employee_id,
        employee,
        employees
    )
