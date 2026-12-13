"""Prewritten entry point. Run: python main.py TM-7101 (or python main.py)."""
import re
import sys
from pathlib import Path

from graph import build_workflow


DATA_DIR = Path(__file__).resolve().parent / "data" / "incidents"


def process_incident(incident_id: str) -> dict:
    """Run one incident. Unknown IDs exit before any Gemini calls."""
    incident_id = incident_id.strip().upper()
    if not re.fullmatch(r"TM-\d{4}", incident_id):
        print(f"Incident not found: {incident_id}")
        return {}

    input_file = DATA_DIR / f"{incident_id}.txt"
    if not input_file.is_file():
        print(f"Incident not found: {incident_id}")
        return {}

    state = {"incident_id": incident_id,
             "incident_text": input_file.read_text(encoding="utf-8")}
    result = build_workflow().invoke(state)

    analysis = result["incident_analysis"]
    print(f"Incident ID: {incident_id}")
    print(f"Vehicle: {analysis.vehicle_number}")
    print(f"Type: {analysis.incident_type}")
    print(f"Reported claim: {analysis.claim_value}")
    print(f"Incident date: {analysis.incident_date}")
    print(f"Issue: {analysis.issue_summary}")
    print(f"Decision: {result['decision']}")
    print(f"Reason: {result['reason']}")
    print(f"Coordinator reply: {result['coordinator_reply']}")
    return result


if __name__ == "__main__":
    incident_id = sys.argv[1] if len(sys.argv) > 1 else input("Enter incident ID: ")
    process_incident(incident_id)
