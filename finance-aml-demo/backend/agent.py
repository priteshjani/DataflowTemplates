from mcp.server.fastmcp import FastMCP
from db import db_instance

# Initialize Database
db_instance.connect()

# Create MCP Server for Agent
mcp = FastMCP("AML Agent Tools")

@mcp.tool()
def list_active_alerts() -> str:
    """Lists all AML alerts that are currently NEW or INVESTIGATING."""
    alerts = db_instance.get_alerts()
    active_alerts = [a for a in alerts if a['status'] in ['NEW', 'INVESTIGATING']]
    return str(active_alerts)

@mcp.tool()
def get_transaction_details(transaction_id: int) -> str:
    """Gets detailed information about a specific transaction by ID."""
    txn = db_instance.get_transaction_details(transaction_id)
    if txn:
        return str(txn)
    return "Transaction not found."

@mcp.tool()
def investigate_alert(alert_id: int) -> str:
    """Sets an alert status to INVESTIGATING."""
    if db_instance.update_alert_status(alert_id, "INVESTIGATING"):
        return f"Alert {alert_id} is now under investigation."
    return "Failed to update alert status."

@mcp.tool()
def close_alert(alert_id: int, reason: str) -> str:
    """Closes an alert. Reason must be 'FALSE_POSITIVE' or 'REPORTED'."""
    status = f"CLOSED_{reason}"
    if db_instance.update_alert_status(alert_id, status):
        return f"Alert {alert_id} closed as {reason}."
    return "Failed to close alert."

if __name__ == "__main__":
    # fastmcp run handles the stdio loop by default when the script is executed
    mcp.run()
