"""Score the triage rules against the labeled synthetic lead set.

Usage: python -m services.api.evals.run_triage_eval
"""

import json
from collections import Counter
from pathlib import Path

from services.api.app.triage import InboundLead, TriageRequest, triage_lead

DATASET = Path(__file__).with_name("triage_leads.json")
STATUSES = ["do_not_contact", "human_handoff", "qualified", "nurture"]


def evaluate(path: Path = DATASET) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    confusion: Counter[tuple[str, str]] = Counter()
    misses = []
    for case in data["leads"]:
        got = triage_lead(TriageRequest(lead=InboundLead(**case["lead"]))).status
        confusion[(case["expected_status"], got)] += 1
        if got != case["expected_status"]:
            misses.append({"id": case["id"], "expected": case["expected_status"], "got": got, "why": case["why"]})
    total = sum(confusion.values())
    recall = {}
    for status in STATUSES:
        expected = sum(n for (e, _), n in confusion.items() if e == status)
        recall[status] = confusion[(status, status)] / expected if expected else None
    return {
        "total": total,
        "accuracy": sum(confusion[(s, s)] for s in STATUSES) / total,
        "recall": recall,
        "misses": misses,
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
