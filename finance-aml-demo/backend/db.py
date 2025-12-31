import os
import datetime
from typing import List, Dict, Any, Optional

try:
    import oracledb
except ImportError:
    oracledb = None

class Database:
    def __init__(self):
        self.user = os.environ.get("DB_USER", "aml_user")
        self.password = os.environ.get("DB_PASSWORD", "SecurePassword123")
        self.dsn = os.environ.get("DB_DSN", "localhost:1521/ORCL")
        self.mock_mode = os.environ.get("MOCK_DB", "true").lower() == "true"
        self.pool = None

        if oracledb is None:
            print("oracledb module not found. Forcing Mock Mode.")
            self.mock_mode = True

    def connect(self):
        if not self.mock_mode and oracledb:
            try:
                self.pool = oracledb.create_pool(
                    user=self.user,
                    password=self.password,
                    dsn=self.dsn,
                    min=1,
                    max=5,
                    increment=1
                )
                print("Connected to Oracle Database")
            except Exception as e:
                print(f"Failed to connect to Oracle: {e}. Falling back to Mock mode.")
                self.mock_mode = True

    def get_connection(self):
        if self.mock_mode:
            return MockConnection()
        return self.pool.acquire()

    def close_connection(self, conn):
        if not self.mock_mode and conn:
            self.pool.release(conn)

    def get_alerts(self) -> List[Dict[str, Any]]:
        if self.mock_mode:
            return [
                {"id": 1, "transaction_id": 101, "type": "STRUCTURING", "severity": "HIGH", "status": "NEW", "date": "2023-10-27"},
                {"id": 2, "transaction_id": 102, "type": "RAPID_MOVEMENT", "severity": "MEDIUM", "status": "INVESTIGATING", "date": "2023-10-26"}
            ]

        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT alert_id, transaction_id, alert_type, severity, status, created_at FROM aml_alerts")
        columns = [col[0].lower() for col in cursor.description]
        results = [dict(zip(columns, row)) for row in cursor.fetchall()]
        cursor.close()
        self.close_connection(conn)
        return results

    def get_transaction_details(self, transaction_id: int) -> Dict[str, Any]:
        if self.mock_mode:
            return {"id": transaction_id, "amount": 9900.00, "currency": "USD", "sender": "John Doe", "recipient": "Offshore Inc", "bank": "Cayman Bank"}

        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT t.transaction_id, t.amount, t.currency, t.transaction_type, t.recipient_account, t.recipient_bank, c.first_name, c.last_name
            FROM transactions t
            JOIN customers c ON t.customer_id = c.customer_id
            WHERE t.transaction_id = :tid
        """, tid=transaction_id)
        row = cursor.fetchone()
        if row:
            columns = [col[0].lower() for col in cursor.description]
            result = dict(zip(columns, row))
        else:
            result = None
        cursor.close()
        self.close_connection(conn)
        return result

    def update_alert_status(self, alert_id: int, status: str) -> bool:
        if self.mock_mode:
            print(f"Mock: Updated alert {alert_id} to {status}")
            return True

        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE aml_alerts SET status = :status WHERE alert_id = :aid", status=status, aid=alert_id)
            conn.commit()
            success = True
        except Exception:
            success = False
        finally:
            cursor.close()
            self.close_connection(conn)
        return success

class MockConnection:
    def cursor(self):
        return self
    def execute(self, *args, **kwargs):
        pass
    def fetchall(self):
        return []
    def fetchone(self):
        return None
    def close(self):
        pass
    def commit(self):
        pass

db_instance = Database()
