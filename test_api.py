"""
Quick API test script to demonstrate the workflow engine.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_workflow():
    """Test the complete workflow."""
    
    print("=" * 70)
    print("WORKFLOW ENGINE - API TEST")
    print("=" * 70)
    
    # Step 1: Create Graph
    print("\n[STEP 1] Creating Code Review Graph...")
    response = requests.post(
        f"{BASE_URL}/graph/create",
        json={"workflow_type": "code_review"}
    )
    
    if response.status_code != 200:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return
    
    graph_data = response.json()
    graph_id = graph_data["graph_id"]
    print(f"✅ Graph created successfully!")
    print(f"   Graph ID: {graph_id}")
    print(f"   Name: {graph_data['name']}")
    
    # Step 2: Run Graph
    print("\n[STEP 2] Running Code Review Workflow...")
    
    sample_code = """
def calculate_sum(numbers):
    total = 0
    for num in numbers:
        total = total + num
    return total

def multiply(a, b):
    return a * b

def process_data(data):
    result = []
    for item in data:
        if item > 0:
            if item < 100:
                if item % 2 == 0:
                    result.append(item * 2)
    return result
"""
    
    response = requests.post(
        f"{BASE_URL}/graph/run",
        json={
            "graph_id": graph_id,
            "initial_state": {
                "code": sample_code,
                "quality_threshold": 95
            }
        }
    )
    
    if response.status_code != 200:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return
    
    run_data = response.json()
    run_id = run_data["run_id"]
    
    print(f"✅ Workflow executed successfully!")
    print(f"   Run ID: {run_id}")
    print(f"   Status: {run_data['status']}")
    
    # Step 3: Display Results
    print("\n[STEP 3] Workflow Results")
    print("-" * 70)
    
    final_state = run_data["final_state"]
    
    print(f"\n📊 Functions Found: {len(final_state.get('functions', []))}")
    for func in final_state.get('functions', []):
        print(f"   - {func['name']} (line {func['start_line']})")
    
    print(f"\n📈 Complexity Score: {final_state.get('complexity_score', 0)}/10")
    
    issues = final_state.get('issues', [])
    print(f"\n⚠️  Issues Found: {len(issues)}")
    for issue in issues:
        print(f"   - {issue}")
    
    quality_score = final_state.get('quality_score', 0)
    print(f"\n✨ Quality Score: {quality_score}/100")
    
    suggestions = final_state.get('suggestions', [])
    print(f"\n💡 Suggestions: {len(suggestions)}")
    for suggestion in suggestions:
        print(f"   - {suggestion}")
    
    # Step 4: Query State
    print("\n[STEP 4] Querying Run State...")
    response = requests.get(f"{BASE_URL}/graph/state/{run_id}")
    
    if response.status_code != 200:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return
    
    state_data = response.json()
    print(f"✅ State retrieved successfully!")
    print(f"   Current Node: {state_data['current_node']}")
    print(f"   Status: {state_data['status']}")
    print(f"   Total Logs: {len(state_data['logs'])}")
    
    # Step 5: Display Execution Log
    print("\n[STEP 5] Execution Log")
    print("-" * 70)
    for log in state_data['logs']:
        print(f"   {log}")
    
    print("\n" + "=" * 70)
    print("✅ ALL TESTS PASSED - WORKFLOW ENGINE IS WORKING!")
    print("=" * 70)


if __name__ == "__main__":
    try:
        test_workflow()
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\nMake sure the server is running:")
        print("  uvicorn app.main:app --reload --port 8000")
