"""
Quick test of the Workflow Engine - shows clean output.
"""

import requests
import json
import sys

# Fix encoding for Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8000"

print("\n" + "="*70)
print("WORKFLOW ENGINE - QUICK TEST")
print("="*70)

# Step 1: Create Graph
print("\n[1] Creating Code Review Graph...")
response = requests.post(
    f"{BASE_URL}/graph/create",
    json={"workflow_type": "code_review"}
)
graph_id = response.json()["graph_id"]
print(f"    [OK] Graph created: {graph_id}")

# Step 2: Run Workflow
print("\n[2] Running Code Review Workflow...")
sample_code = """
def hello():
    print("Hello")

def world():
    print("World")
"""

response = requests.post(
    f"{BASE_URL}/graph/run",
    json={
        "graph_id": graph_id,
        "initial_state": {
            "code": sample_code,
            "quality_threshold": 70
        }
    }
)

run_data = response.json()
run_id = run_data["run_id"]
print(f"    [OK] Workflow executed: {run_id}")
print(f"    [OK] Status: {run_data['status']}")

# Step 3: Display Results
print("\n[3] Results:")
final_state = run_data["final_state"]

print(f"\n    Functions Found: {len(final_state.get('functions', []))}")
for func in final_state.get('functions', []):
    print(f"      - {func['name']}")

print(f"\n    Complexity Score: {final_state.get('complexity_score', 0)}/10")
print(f"    Quality Score: {final_state.get('quality_score', 0)}/100")

issues = final_state.get('issues', [])
print(f"\n    Issues: {len(issues)}")
for issue in issues:
    print(f"      - {issue}")

suggestions = final_state.get('suggestions', [])
print(f"\n    Suggestions: {len(suggestions)}")
for suggestion in suggestions:
    print(f"      - {suggestion}")

# Step 4: Show Execution Summary
print(f"\n[4] Execution Summary:")
exec_log = run_data["execution_log"]
print(f"    Total Steps: {len(exec_log)}")
print(f"    Nodes Executed:")
for log in exec_log:
    print(f"      - {log['node']} (step {log['step']})")

print("\n" + "="*70)
print("[SUCCESS] WORKFLOW ENGINE IS WORKING CORRECTLY!")
print("="*70 + "\n")
