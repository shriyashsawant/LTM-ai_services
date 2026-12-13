"""LangGraph nodes. Candidate implements only the three validation branches."""
from agents import analyze_incident, generate_coordinator_reply
from state import ClaimState
from tools import lookup_transport_record
from datetime import datetime


def triage_and_extract(state: ClaimState) -> dict:
    """Prewritten: Gemini call 1, returning incident_analysis update."""
    analysis = analyze_incident(state["incident_text"])
    return {"incident_analysis": analysis}


def check_late_arrival(state: ClaimState) -> dict:
    """Late arrival: missing data, >15 minute mismatch, then 30 minute threshold.

    Return {'transport_record': dict, 'decision': str, 'reason': str}.
    """
    # TODO: Read vehicle_number and claim_value from state["incident_analysis"].
    # See instructions Section 7 for the Pydantic state object and tool call.
    # If record, required arrival, or valid arrival date is missing: needs_review.
    # If abs(cl
    # aim_value - actual_delay_minutes) > 15: needs_review.
    # Else actual delay <= 30: rejected; > 30: approved.
    analysis = state['incident_analysis']
    record = lookup_transport_record.invoke({"vehicle_number": analysis.vehicle_number})
    if not record or not record['scheduled_arrival'] or not record['actual_arrival']:
        return {'transport_record': record, 'decision': 'needs_review', 'reason': 'Missing transport record, scheduled or actual arrival time.'}
    scheduled_arrival = datetime.fromisoformat(record['scheduled_arrival'])
    actual_arrival = datetime.fromisoformat(record['actual_arrival'])
    delay_minutes = (actual_arrival - scheduled_arrival).total_seconds() / 60
    if abs(analysis.claim_value - delay_minutes) > 15:
        return {'transport_record': record, 'decision': 'needs_review', 'reason': 'Claim value and delay do not match.'}
    if delay_minutes <=30:
        return {"transport_record": record, "decision": "rejected", "reason": f"Delay {delay_minutes:.0f} minutes is within 30-minute limit"}
    else:
        return {'transport_record': record, 'decision': 'approved', 'reason': 'Claim value and delay match.'}


def check_breakdown(state: ClaimState) -> dict:
    """Breakdown: missing record, status, insurance, then INR 25,000 threshold.

    Return {'transport_record': dict, 'decision': str, 'reason': str}.
    """
    # TODO: Read incident_date from state["incident_analysis"].
    # Parse incident/insurance dates safely (invalid -> needs_review).
    # Missing record => needs_review; non-breakdown status => rejected;
    # missing/expired insurance => needs_review; claim > 25000 => needs_review;
    # otherwise approved.

    analysis = state["incident_analysis"]
    record = lookup_transport_record.invoke({"vehicle_number": analysis.vehicle_number})
    if not record:
        return {"transport_record": record, "decision": "needs_review", "reason": "Transport record not found"}
    
    if record['trip_status'].strip().lower()!='breakdown':
        return{'record':record,'decision':'rejected','reason':'Trip status is not breakdown'}
    if not analysis.incident_date or not record['insurance_valid_until']:
        return{'record':record,'decision':'needs_review','reason':'Insurance expired'}
    try:
        scheduled = datetime.fromisoformat(str(record["scheduled_arrival"]))
        actual = datetime.fromisoformat(str(record["actual_arrival"]))
    except ValueError:
        return {"transport_record": record, "decision": "needs_review", "reason": "Invalid insurance or incident date"}

    if record['valid_until']< analysis.incident_date:
        return{"record":record,"decision":'needs_review','reason':'Insurance has expired'}
    if analysis.claim_value > 25000:
        return{"record":record,"decision":'needs_review','reason':'Claim value exceeds INR 25,000'}
    return{"record":record,"decision":'approved','reason':'Breakdown approved'}



def check_fuel_variance(state: ClaimState) -> dict:
    """Fuel: missing record or fuel fields, then excess fuel over 5 litres.

    Return {'transport_record': dict, 'decision': str, 'reason': str}.
    """
    # TODO: Missing record/fuel => needs_review; excess <= 5 rejected;
    # excess > 5 approved. Do not add distance deviation rules.
    analysis = state["incident_analysis"]
    record = lookup_transport_record.invoke({"vehicle_number": analysis.vehicle_number})
    if not record['actual_fuel_litres'] or not record['approved_fuel_litres']:
        return {'record':record,'decision':'needs_review','reason':'Actual and approved fuel'}
    excess_litres = record['actual_fuel_litres']- record['approved_fuel_litres']
    if excess_litres <= 5 :
        return{'record':record,'decision':'rejected','reason':'fuel claim is within 5 litres'}
    if excess_litres > 5 :
        return{'record':record,'decision':'approved','reason':'fuel claim is approved as per guidelines'}


def write_reply(state: ClaimState) -> dict:
    """Prewritten: Gemini call 2 after deterministic validation."""
    return {"coordinator_reply": generate_coordinator_reply(
        state["incident_text"], state["incident_analysis"],
        state["decision"], state["reason"],
    )}
