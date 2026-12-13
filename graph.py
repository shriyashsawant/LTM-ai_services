"""LangGraph routing and graph construction. Complete both functions."""
from langgraph.graph import END, START, StateGraph
from state import ClaimState
from nodes import (
    triage_and_extract, check_late_arrival,
    check_breakdown, check_fuel_variance, write_reply,
)


def route_by_type(state: ClaimState) -> str:
    """Return exactly one: check_late_arrival, check_breakdown, check_fuel_variance."""
    # TODO: Read the Pydantic incident_type from state["incident_analysis"].
    # Map late_arrival/breakdown/fuel_variance to their check_* node names.
    raise NotImplementedError("Complete graph routing")


def build_workflow():
    """Return the compiled StateGraph: triage -> one validator -> reply -> END."""
    # TODO: Add nodes, START->triage, conditional branches, validator->reply,
    # EACH validation node -> write_reply, then write_reply->END;
    # compile and return the graph. See instructions Section 8.
    raise NotImplementedError("Complete LangGraph wiring")
