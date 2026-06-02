import json
import os
from typing import Any

# Load fake orders database
ORDERS_FILE = os.path.join(os.path.dirname(__file__), "fake_orders.json")

def load_orders() -> dict[int, dict[str, Any]]:
    """Load orders from JSON file."""
    with open(ORDERS_FILE, "r") as f:
        data = json.load(f)
    return {order["order_id"]: order for order in data["orders"]}

# Load orders once at module level
ORDERS_DB = load_orders()

# Refund policy rules by category
REFUND_POLICIES = {
    "electronics": {
        "description": "Electronics",
        "window_days": 30,
        "condition": "Must be in original condition with all accessories",
        "restocking_fee": "15%"
    },
    "clothing": {
        "description": "Clothing",
        "window_days": 60,
        "condition": "Must have tags attached and unworn",
        "restocking_fee": "None"
    },
    "appliances": {
        "description": "Appliances",
        "window_days": 45,
        "condition": "Must be unopened or like-new condition",
        "restocking_fee": "10%"
    }
}

# Tool implementations

def get_order(order_id: int) -> dict[str, Any]:
    """
    Retrieve order details from the fake database.
    
    Args:
        order_id: The order ID to look up
        
    Returns:
        Dictionary with order details or error message
    """
    try:
        order_id = int(order_id)
        if order_id in ORDERS_DB:
            order = ORDERS_DB[order_id].copy()
            return {
                "success": True,
                "data": order
            }
        else:
            return {
                "success": False,
                "error": f"Order {order_id} not found in database"
            }
    except ValueError:
        return {
            "success": False,
            "error": f"Invalid order ID: {order_id}. Must be a number."
        }

def get_shipping(order_id: int) -> dict[str, Any]:
    """
    Get shipping status for an order.
    
    Args:
        order_id: The order ID to look up
        
    Returns:
        Dictionary with shipping status
    """
    try:
        order_id = int(order_id)
        if order_id not in ORDERS_DB:
            return {
                "success": False,
                "error": f"Order {order_id} not found"
            }
        
        order = ORDERS_DB[order_id]
        status = order.get("status", "unknown")
        
        shipping_info = {
            "order_id": order_id,
            "status": status,
            "estimated_delivery": order.get("estimated_delivery"),
            "actual_delivery": order.get("actual_delivery"),
            "product_name": order.get("product_name")
        }
        
        # Add context-specific message
        if status == "in-transit":
            shipping_info["message"] = f"Your order is on the way and should arrive by {order.get('estimated_delivery')}"
        elif status == "delivered":
            shipping_info["message"] = f"Your order was delivered on {order.get('actual_delivery')}"
        elif status == "processing":
            shipping_info["message"] = "Your order is being prepared for shipment"
        elif status == "cancelled":
            shipping_info["message"] = "This order has been cancelled"
        elif status == "returned":
            shipping_info["message"] = "This order has been returned"
        elif status == "disputed":
            shipping_info["message"] = "This order is currently under dispute. An agent will contact you soon."
        
        return {
            "success": True,
            "data": shipping_info
        }
    except ValueError:
        return {
            "success": False,
            "error": f"Invalid order ID: {order_id}"
        }

def check_refund_policy(category: str) -> dict[str, Any]:
    """
    Get refund policy for a product category.
    
    Args:
        category: The product category (e.g., 'electronics', 'clothing', 'appliances')
        
    Returns:
        Dictionary with refund policy details
    """
    category_lower = category.lower().strip()
    
    if category_lower in REFUND_POLICIES:
        policy = REFUND_POLICIES[category_lower].copy()
        policy["category"] = category_lower
        policy["success"] = True
        return policy
    else:
        available = ", ".join(REFUND_POLICIES.keys())
        return {
            "success": False,
            "error": f"Unknown category '{category}'. Available categories: {available}"
        }

def escalate_to_human(reason: str) -> dict[str, Any]:
    """
    Escalate a customer issue to a human agent.
    
    Args:
        reason: The reason for escalation
        
    Returns:
        Dictionary with confirmation of escalation
    """
    if not reason or len(reason.strip()) == 0:
        reason = "Customer requested assistance"
    
    return {
        "success": True,
        "message": "Your request has been escalated to a human agent",
        "reason": reason,
        "ticket_id": f"TICKET-{hash(reason) % 100000:05d}",
        "note": "A customer service representative will contact you within 24 hours."
    }

def call_tool(tool_name, **kwargs):
    """
    Dispatch function to route tool calls to implementation.
    
    Args:
        tool_name: Name of the tool to call
        **kwargs: Arguments to pass to the tool
        
    Returns:
        Result from the tool
    """
    tools = {
        "get_order": get_order,
        "get_shipping": get_shipping,
        "check_refund_policy": check_refund_policy,
        "escalate_to_human": escalate_to_human
    }
    
    if tool_name not in tools:
        return {"error": f"Unknown tool: {tool_name}"}
    
    try:
        return tools[tool_name](**kwargs)
    except TypeError as e:
        return {"error": f"Invalid arguments for {tool_name}: {str(e)}"}
