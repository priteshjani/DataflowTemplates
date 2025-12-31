# Finance AML Module with Oracle 19c & MCP

This project demonstrates a Finance Anti-Money Laundering (AML) module.
It uses **Oracle 19c** (on GCP) for data storage, a **FastAPI** backend for the React UI, and a dedicated **MCP Agent** script for AI integration.

## Architecture

- **Database**: Oracle 19c (Transactions, Customers, Alerts).
- **Backend**:
  - `server.py`: FastAPI REST API for the React UI.
  - `agent.py`: MCP Server for AI Agents (e.g., Gemini, Claude Desktop).
- **Frontend**: React (Bootstrap).

## Prerequisites

1.  **Google Cloud Platform Project** with Oracle 19c (BMS or compute engine) or valid connection string.
2.  Python 3.9+
3.  Node.js & npm
4.  Oracle Instant Client (if running locally against real DB).

## Setup Instructions

### 1. Database Setup

If you have an Oracle 19c instance, run the SQL script to create the schema:

```bash
sqlplus sys/password@//hostname:1521/service_name as sysdba @database/schema.sql
```

*Note: Edit `database/schema.sql` if you want to change the user/password.*

### 2. Backend Setup

Navigate to the `backend` directory:

```bash
cd backend
pip install -r requirements.txt
```

**Configuration**:
Set environment variables for your Oracle DB. If you don't set them, the backend will run in **MOCK MODE** (using in-memory data).

```bash
export DB_USER=aml_user
export DB_PASSWORD=SecurePassword123
export DB_DSN=localhost:1521/ORCL
export MOCK_DB=false
```

**Run API Server (for UI)**:

```bash
python server.py
```
The server runs on `http://localhost:8000`.

### 3. Frontend Setup

Navigate to the `frontend` directory:

```bash
cd frontend
npm install
npm start
```

The UI will open at `http://localhost:3000`.

### 4. Agent Integration (MCP)

This project uses the Model Context Protocol (MCP) to allow AI agents to interact with the AML database.

To connect an MCP client (like an IDE extension or Agent wrapper) to this server, you should point it to the `agent.py` script.

**Stdio Mode (Recommended):**

Configure your MCP client to run:
```bash
python3 /path/to/finance-aml-demo/backend/agent.py
```

This script outputs JSON-RPC messages over stdio, which is the standard transport for local MCP agents.

## Features

- **Dashboard**: View AML alerts, check transaction details, and update status.
- **AI Agent**: The agent can "Investigate alerts", "Check customer risk score", etc., using natural language through the MCP interface.
