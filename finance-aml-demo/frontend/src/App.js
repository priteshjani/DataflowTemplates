import React, { useState, useEffect } from 'react';
import axios from 'axios';
import 'bootstrap/dist/css/bootstrap.min.css';

const API_BASE = "http://localhost:8000/api";

function App() {
  const [alerts, setAlerts] = useState([]);
  const [selectedAlert, setSelectedAlert] = useState(null);
  const [transaction, setTransaction] = useState(null);

  useEffect(() => {
    fetchAlerts();
  }, []);

  const fetchAlerts = async () => {
    try {
      const res = await axios.get(`${API_BASE}/alerts`);
      setAlerts(res.data);
    } catch (err) {
      console.error("Error fetching alerts", err);
    }
  };

  const fetchTransaction = async (txnId) => {
    try {
      const res = await axios.get(`${API_BASE}/transactions/${txnId}`);
      setTransaction(res.data);
    } catch (err) {
      console.error("Error fetching transaction", err);
    }
  };

  const handleSelectAlert = (alert) => {
    setSelectedAlert(alert);
    fetchTransaction(alert.transaction_id || alert.transaction_id); // Handle case sensitivity if any
  };

  const updateStatus = async (status) => {
    if (!selectedAlert) return;
    try {
      await axios.put(`${API_BASE}/alerts/${selectedAlert.id || selectedAlert.alert_id}/status`, { status });
      fetchAlerts();
      setSelectedAlert(prev => ({...prev, status: status}));
    } catch (err) {
      alert("Failed to update status");
    }
  };

  return (
    <div className="container mt-4">
      <h1 className="mb-4">Finance AML Dashboard</h1>

      <div className="row">
        <div className="col-md-5">
          <h3>Alerts Queue</h3>
          <div className="list-group">
            {alerts.map(alert => (
              <button
                key={alert.id || alert.alert_id}
                className={`list-group-item list-group-item-action ${selectedAlert === alert ? 'active' : ''}`}
                onClick={() => handleSelectAlert(alert)}
              >
                <div className="d-flex w-100 justify-content-between">
                  <h5 className="mb-1">{alert.type || alert.alert_type}</h5>
                  <small>{alert.status}</small>
                </div>
                <p className="mb-1">Severity: {alert.severity}</p>
                <small>Txn ID: {alert.transaction_id}</small>
              </button>
            ))}
          </div>
        </div>

        <div className="col-md-7">
          {selectedAlert ? (
            <div className="card">
              <div className="card-header">
                Alert Investigation: #{selectedAlert.id || selectedAlert.alert_id}
              </div>
              <div className="card-body">
                <h5 className="card-title">Status: <span className="badge bg-secondary">{selectedAlert.status}</span></h5>
                <hr />
                {transaction ? (
                  <div>
                    <h6>Transaction Details</h6>
                    <p><strong>Amount:</strong> {transaction.amount} {transaction.currency}</p>
                    <p><strong>Type:</strong> {transaction.transaction_type || 'N/A'}</p>
                    <p><strong>Sender:</strong> {transaction.first_name ? `${transaction.first_name} ${transaction.last_name}` : transaction.sender}</p>
                    <p><strong>Recipient:</strong> {transaction.recipient_account} ({transaction.recipient_bank || transaction.bank})</p>
                  </div>
                ) : (
                  <p>Loading transaction details...</p>
                )}

                <hr />
                <h6>Actions</h6>
                <div className="btn-group">
                  <button className="btn btn-warning" onClick={() => updateStatus("INVESTIGATING")}>Investigate</button>
                  <button className="btn btn-success" onClick={() => updateStatus("CLOSED_FALSE_POSITIVE")}>Close (False Positive)</button>
                  <button className="btn btn-danger" onClick={() => updateStatus("CLOSED_REPORTED")}>Report & Close</button>
                </div>
              </div>
            </div>
          ) : (
            <div className="alert alert-info">Select an alert to view details.</div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
