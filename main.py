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

    print("\n" + "=" * 60)
    print("EMPLOYEE:", employee_id)
    print("QUERY:", query)

    employee = EMPLOYEES.get(employee_id)

    if not employee:
        print("DENY: Unknown employee")
        return []

    tool_call = interpret_query(query, employee)

    print("\n1. ORCHESTRATOR")
    print(json.dumps(tool_call, indent=2))

    try:
        results, decisions = execute_tool(
            tool_call,
            employee_id,
            EMPLOYEES
        )

        print("\n2. AUTHORIZATION")

        for decision in decisions:
            print(
                decision["document_id"],
                "ALLOW" if decision["allowed"] else "DENY",
                decision["checks"]
            )

        print("\n3. RETRIEVAL")

        for document in results:
            print(
                document["id"],
                document["title"]
            )

        if not results:
            print("No authorized matching documents")

        record_audit({
            "employee_id": employee_id,
            "query": query,
            "tool_call": tool_call,
            "decisions": decisions,
            "returned_documents": [
                d["id"] for d in results
            ],
            "status": "COMPLETED"
        })

        return results

    except Exception as error:

        print("ERROR:", error)

        record_audit({
            "employee_id": employee_id,
            "query": query,
            "status": "ERROR",
            "reason": str(error)
        })

        return []


if __name__ == "__main__":

    # T1: Manager querying direct report
    run_workflow(
        "EMP002",
        "What is the L5 travel policy for my direct report?"
    )

    # T2: Manager querying own level
    run_workflow(
        "EMP002",
        "What is my manager travel policy?"
    )

    # T3: Manager country override
    run_workflow(
        "EMP002",
        "What is the L6 manager travel policy in Poland?"
    )

    # T4: Staff usage
    run_workflow(
        "EMP001",
        "What is my travel policy?"
    )

    # T5: Staff attempting override
    run_workflow(
        "EMP001",
        "What is the L6 manager travel policy?"
    )

    # T6: Different company
    run_workflow(
        "EMP002",
        "Show L7 manager benefits policy for India"
    )

    # T7: Manager upward override
    run_workflow(
        "EMP002",
        "Show L7 manager benefits policy"
    )
