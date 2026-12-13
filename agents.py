"""Candidate agent module: complete schema and two Gemini functions.

Prompt templates and the model-initialization helper are provided.
See instructions/ for the three function contracts.
"""
import os
from typing import Literal

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field


MODEL_NAME = "gemini-3.5-flash-lite"

# TASK A: Complete ONLY the two FILL_IN placeholders below.
# Claim units/date policy are supplied; keep {incident_text} unchanged.
ANALYSIS_PROMPT = """
You analyse incident reports for RapidRoute Logistics.
Classify the report into: "FILL_IN_THE_THREE_SUPPORTED_INCIDENT_TYPES".
Extract these fields: "FILL_IN_ALL_FIVE_REQUIRED_FIELDS".
Interpret claim_value as: "delay minutes for late_arrival; repair amount in INR for breakdown; claimed excess fuel in litres for fuel_variance".
Incident date format: "use YYYY-MM-DD when reported, otherwise null (including for breakdown); never invent a date".
Do not invent vehicle registrations, amounts, or incident dates.
Report:\n{incident_text}
"""

# TASK B: The reply prompt is supplied; do not change the four {named_fields}.
# Implement generate_coordinator_reply() below.
REPLY_PROMPT = """
Write a response for a RapidRoute transport coordinator.
Tone and length: "professional and concise, 2 to 4 short sentences with a clear next step".
Mandatory safeguards: "repeat the Python decision and reason faithfully; do not change the decision or invent facts".
Incident text: {incident_text}
Incident analysis: {incident_analysis}
Python decision: {decision}
Python reason: {reason}
Respond with a concise coordinator-ready message.
"""


class IncidentAnalysis(BaseModel):
    """TODO: Define all five required Pydantic fields and their constraints.

    See Section 5 of the instructions. Keep this class name unchanged.
    """
    ...
    vehicle_number : str
    incident_type : Literal['late_arrival','breakdown','fuel_variance']
    claim_value : float
    incident_date : str| None = None
    issue_summary : str 


def _get_llm() -> ChatGoogleGenerativeAI:
    load_dotenv()
    if not os.getenv("GOOGLE_API_KEY"):
        raise RuntimeError("Missing GOOGLE_API_KEY. Run python setup.py first.")
    return ChatGoogleGenerativeAI(model=MODEL_NAME, temperature=0)


def analyze_incident(incident_text: str) -> IncidentAnalysis:
    """TODO: Make one structured Gemini call and return IncidentAnalysis."""
    ...
    llm = _get_llm
    structured = llm.with_structured_output(IncidentAnalysis)
    return structured.invoke(ANALYSIS_PROMPT.format(incident_text=incident_text))


def generate_coordinator_reply(
    incident_text: str,
    incident_analysis: IncidentAnalysis,
    decision: str,
    reason: str,
) -> str:
    """TODO: Make the second Gemini call and return the response text."""
    incident_text : str
    incident_analysis : IncidentAnalysis
    decision : str
    reason : str
    return REPLY_PROMPT.format(incident_text=incident_text,incident_analysis=incident_analysis,decision=decision,reason=reason)
    
