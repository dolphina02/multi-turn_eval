"""Scenario definitions for multi-turn conversations."""
from .base import Scenario, Turn, ExpectedCall
from .insurance import insurance_scenario
from .itsm import itsm_scenario
from .support import support_scenario
from .devops import devops_scenario
from .analytics import analytics_scenario
from .finance import finance_scenario

__all__ = [
    "Scenario",
    "Turn",
    "ExpectedCall",
    "insurance_scenario",
    "itsm_scenario",
    "support_scenario",
    "devops_scenario",
    "analytics_scenario",
    "finance_scenario",
]

# Registry of all scenarios
SCENARIOS = {
    "insurance": insurance_scenario,
    "itsm": itsm_scenario,
    "support": support_scenario,
    "devops": devops_scenario,
    "analytics": analytics_scenario,
    "finance": finance_scenario,
}
