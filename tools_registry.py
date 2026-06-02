"""
Tool definitions and registry for the customer service agent.
"""

from data import get_order, get_shipping, check_refund_policy, escalate_to_human
from dotenv import load_dotenv
from pathlib import Path

dotenv_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=dotenv_path)

FUNCTIONS = [
    {
        "name": "get_order",
        "description": "Retrieve detailed information about a customer's order including product, status, price, and delivery dates.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "integer",
                    "description": "The unique identifier of the order",
                }
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "get_shipping",
        "description": "Get the current shipping status and delivery information for an order.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "integer",
                    "description": "The unique identifier of the order to track",
                }
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "check_refund_policy",
        "description": "Retrieve the refund policy for a specific product category.",
        "parameters": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "description": "The product category, e.g. electronics, clothing, or appliances.",
                }
            },
            "required": ["category"],
        },
    },
    {
        "name": "escalate_to_human",
        "description": "Escalate the customer issue to a human agent for further assistance.",
        "parameters": {
            "type": "object",
            "properties": {
                "reason": {
                    "type": "string",
                    "description": "The reason for escalation to a human agent.",
                }
            },
            "required": ["reason"],
        },
    },
]

TOOL_MAPPING = {
    "get_order": get_order,
    "get_shipping": get_shipping,
    "check_refund_policy": check_refund_policy,
    "escalate_to_human": escalate_to_human,
}

# Helper for manual dispatch if needed
from data import call_tool


def process_tool_call(tool_name, tool_input):
    """
    Process a tool call from OpenAI and return the result.
    
    Args:
        tool_name: Name of the tool to call
        tool_input: Dictionary of arguments for the tool
        
    Returns:
        Result from the tool call
    """
    return call_tool(tool_name, **tool_input)
