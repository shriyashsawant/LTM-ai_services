"""Shared LangGraph state. Prewritten for candidates."""
from typing import TypedDict
from agents import IncidentAnalysis


class ClaimState(TypedDict, total=False):
    incident_id: str
    incident_text: str
    incident_analysis: IncidentAnalysis
    transport_record: dict
    decision: str
    reason: str
    coordinator_reply: str
