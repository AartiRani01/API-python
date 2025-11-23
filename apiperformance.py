import time
import requests
from datetime import datetime
from flask import Flask, jsonify

# --- Configuration ---
app = Flask(__name__)

# Simulated SQLite/DB for metric storage
PERFORMANCE_LOG = [] # [{"endpoint": "/test", "latency": 150, "status_code": 200, "timestamp": "..."}, ...]

# --- Simulated Target API (Monitoring Target) ---
@app.route('/api/data', methods=['GET'])
def simulated_api_data():
    """A simulated API endpoint with variable latency and error chance."""
    # Simulate processing time
    delay = time.time()
    if datetime.now().second % 10 == 0:
        time.sleep(0.5) # High latency every 10 seconds
    if datetime.now().second % 15 == 0:
        return jsonify({"error": "Internal Server Error"}), 500 # 500 error every 15 seconds
        
    latency = int((time.time() - delay) * 1000)
    
    return jsonify({"status": "ok", "latency_ms": latency}), 200

# --- Monitoring Agent Logic ---

def run_api_check(endpoint):
    """Sends a request to the target endpoint and logs performance."""
    url = f"http://127.0.0.1:5000{endpoint}" # Target the Flask app itself
    
    try:
        start_time = time.time()
        response = requests.get(url)
        end_time = time.time()
        
        latency_ms = int((end_time - start_time) * 1000)
        status_code = response.status_code
        
        # Log the metric
        log_entry = {
            "endpoint": endpoint,
            "latency_ms": latency_ms,
            "status_code": status_code,
            "timestamp": datetime.now().isoformat()
        }
        PERFORMANCE_LOG.append(log_entry)
        
        print(f"CHECK: {endpoint} | Status: {status_code} | Latency: {latency_ms}ms")
        return True

    except requests.exceptions.ConnectionError:
        print(f"ERROR: Could not connect to API at {url}. Is the Flask app running?")
        return False

# --- Reporting and Visualization (Simulation) ---

@app.route('/monitor/report', methods=['GET'])
def get_performance_report():
    """Generates a simple statistical report from the logs."""
    if not PERFORMANCE_LOG:
        return jsonify({"msg": "No data collected yet"}), 200
        
    latencies = [log["latency_ms"] for log in PERFORMANCE_LOG if log["status_code"] == 200]
    error_count = sum(1 for log in PERFORMANCE_LOG if log["status_code"] >= 400)
    
    report = {
        "total_checks": len(PERFORMANCE_LOG),
        "mean_latency_ms": sum(latencies) / len(latencies) if latencies else 0,
        "max_latency_ms": max(latencies) if latencies else 0,
        "error_count": error_count,
        "error_rate": f"{error_count / len(PERFORMANCE_LOG) * 100:.2f}%"
    }
    
    # In a real system, this data would be fed to Grafana for visualization.
    return jsonify(report), 200

# --- Scheduler for Monitoring (External script logic) ---
def run_monitor_scheduler():
    """Simulates a scheduler running in a separate process/thread."""
    print("--- 10. API Performance Monitor Scheduler (Running in background thread) ---")
    print("Monitoring /api/data every 2 seconds. Press Ctrl+C to stop.")
    while True:
        run_api_check('/api/data')
        time.sleep(2)

# To run this project:
# 1. pip install Flask requests
# 2. Run the main Flask application in one terminal: 
# if __name__ == '__main__':
#     # app.run(debug=False) 
# 3. Run the monitor scheduler in a SECOND terminal (or background thread):
# run_monitor_scheduler()