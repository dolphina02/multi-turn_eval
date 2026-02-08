"""Tests for scenario definitions."""
import pytest
from scenarios import insurance_scenario, itsm_scenario


def test_insurance_scenario_structure():
    """Test insurance scenario is well-formed."""
    assert insurance_scenario.name == "insurance_claim_processing"
    assert len(insurance_scenario.turns) == 7
    assert insurance_scenario.domain == "insurance"
    
    # Check first turn
    first_turn = insurance_scenario.turns[0]
    assert first_turn.turn_number == 1
    assert first_turn.expected_call.decision == "call"
    assert first_turn.expected_call.tool_name == "create_claim"
    
    # Check last turn (no_call)
    last_turn = insurance_scenario.turns[-1]
    assert last_turn.expected_call.decision == "no_call"


def test_itsm_scenario_structure():
    """Test ITSM scenario is well-formed."""
    assert itsm_scenario.name == "itsm_storage_scaling"
    assert len(itsm_scenario.turns) == 7
    assert itsm_scenario.domain == "itsm"
    
    # Check storage request turn
    storage_turn = itsm_scenario.turns[0]
    assert storage_turn.expected_call.tool_name == "create_storage_request"
    assert "size_gb" in storage_turn.expected_call.arguments


def test_scenario_get_turn():
    """Test getting specific turn."""
    turn = insurance_scenario.get_turn(3)
    assert turn.turn_number == 3
    assert turn.expected_call.tool_name == "transcribe_audio"
