import json
from typing import Dict, Any

def export_assessment_json(assessment_data: Dict[str, Any]) -> str:
    """
    Serializes full assessment data into formatted compliant JSON.
    """
    # Clean datetime and serialize
    return json.dumps(assessment_data, indent=2, default=str)
