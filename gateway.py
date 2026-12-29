from retrieval import retrieve

REGISTERED_TOOLS = {"search_policy"}


def execute_tool(tool_call, employee):
    if tool_call.get("tool") not in REGISTERED_TOOLS:
        raise ValueError("Unregistered tool")

    requested_level = tool_call["requested_job_level"]
    expected_override = requested_level != employee["job_level"]

    if type(tool_call.get("override")) is not bool:
        raise ValueError("Override must be a boolean")

    if tool_call["override"] != expected_override:
        raise ValueError("Override classification mismatch")

    return retrieve(
        query=tool_call["query"],
        employee=employee,
        requested_level=requested_level
    )
