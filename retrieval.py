import json
import re
from pathlib import Path

from authorization import authorize

DATA_FILE = Path(__file__).parent / "mock_data/documents.json"

STOPWORDS = {
    "what", "is", "the", "for", "my", "me",
    "show", "policy", "about", "employees",
    "please", "tell", "direct", "report",
    "manager", "staff", "in"
}


def retrieve(tool_call, employee_id, employee, employees):

    documents = json.loads(DATA_FILE.read_text())

    query = tool_call["query"]

    terms = set(re.findall(r"[a-z0-9]+", query.lower()))

    terms = {
        term for term in terms
        if term not in STOPWORDS
        and not re.fullmatch(r"l\d+", term)
        and term not in {"norway", "india", "poland"}
    }

    results = []
    decisions = []

    for document in documents:

        decision = authorize(
            employee_id,
            employee,
            document,
            tool_call,
            employees
        )

        decisions.append({
            "document_id": document["id"],
            "allowed": decision["allowed"],
            "checks": decision["checks"]
        })

        if not decision["allowed"]:
            continue

        searchable = (
            document["title"] + " " + document["content"]
        ).lower()

        if not terms or any(term in searchable for term in terms):
            results.append({
                "id": document["id"],
                "title": document["title"],
                "content": document["content"]
            })

    return results, decisions
