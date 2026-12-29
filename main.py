import json
from pathlib import Path
from orchestrator import interpret_query
from gateway import execute_tool
from audit import record_audit

BASE = Path(__file__).parent
EMPLOYEES = json.loads(
    (BASE / "mock_data/employees.json").read_text()
)


def run_workflow(employee_id, query):
    print("\n" + "=" * 55)
    print("QUERY:", query)

    employee = EMPLOYEES.get(employee_id)

    if not employee:
        print("DENY: Unknown employee")
        record_audit({
            "employee_id": employee_id,
            "status": "DENIED",
            "reason": "Unknown employee"
        })
        return []

    print("1. Session:", employee_id)
    print("   Actual level:", employee["job_level"])

    tool_call = interpret_query(query, employee)

    print("2. Orchestrator:")
    print(json.dumps(tool_call, indent=2))

    try:
        results, decisions = execute_tool(tool_call, employee)

        print("3. Gateway: ACCEPTED")
        print("4. Authorization decisions:")

        for decision in decisions:
            print(
                "  ", decision["document_id"],
                "ALLOW" if decision["allowed"] else "DENY",
                decision["checks"]
            )

        print("5. Retrieved documents:")

        for doc in results:
            print("  ", doc["id"], doc["title"])

        if not results:
            print("   No authorized matching documents")

        record_audit({
            "employee_id": employee_id,
            "actual_level": employee["job_level"],
            "requested_level": tool_call["requested_job_level"],
            "override": tool_call["override"],
            "decisions": decisions,
            "returned_document_ids": [d["id"] for d in results],
            "status": "COMPLETED"
        })

        return results

    except Exception as error:
        print("Workflow error:", error)

        record_audit({
            "employee_id": employee_id,
            "status": "ERROR",
            "reason": str(error)
        })

        return []


if __name__ == "__main__":
    run_workflow("EMP001", "What is my travel policy?")
    run_workflow("EMP001", "What is the L5 travel policy?")
    run_workflow("EMP002", "Show manager travel approval")
    run_workflow("EMP003", "Show management consulting expense policy")
