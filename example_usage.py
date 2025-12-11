"""
Example usage of the Workflow Engine (without FastAPI).
Demonstrates how to use the engine directly in Python.
"""

from app.core.engine import WorkflowEngine
from app.core.state import ExecutionState
from app.workflows.code_review.config import create_code_review_graph


def main():
    """Run a code review workflow example."""
    
    print("=" * 60)
    print("Workflow Engine - Code Review Example")
    print("=" * 60)
    
    # Sample code to review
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
    
    # Create the workflow graph
    print("\n1. Creating Code Review workflow graph...")
    graph = create_code_review_graph()
    print(f"   ✓ Graph created: {graph.name}")
    print(f"   ✓ Nodes: {list(graph.nodes.keys())}")
    
    # Create initial state
    print("\n2. Preparing initial state...")
    initial_state = ExecutionState()
    initial_state.update("code", sample_code)
    initial_state.update("quality_threshold", 60)  # Lower threshold for demo
    print(f"   ✓ Code length: {len(sample_code)} characters")
    print(f"   ✓ Quality threshold: 60/100")
    
    # Create and run engine
    print("\n3. Running workflow engine...")
    engine = WorkflowEngine()
    final_state, execution_log = engine.run(graph, initial_state)
    
    # Display results
    print("\n" + "=" * 60)
    print("EXECUTION RESULTS")
    print("=" * 60)
    
    print(f"\nStatus: {final_state.status}")
    print(f"Total steps: {len(execution_log)}")
    
    print("\n--- Execution Log ---")
    for log in final_state.logs:
        print(f"  {log}")
    
    print("\n--- Final State ---")
    print(f"Functions found: {len(final_state.get('functions', []))}")
    for func in final_state.get('functions', []):
        print(f"  - {func['name']} (line {func['start_line']})")
    
    print(f"\nComplexity Score: {final_state.get('complexity_score', 0)}/10")
    
    issues = final_state.get('issues', [])
    print(f"\nIssues Found: {len(issues)}")
    for issue in issues:
        print(f"  - {issue}")
    
    quality_score = final_state.get('quality_score', 0)
    print(f"\nQuality Score: {quality_score}/100")
    
    suggestions = final_state.get('suggestions', [])
    print(f"\nSuggestions: {len(suggestions)}")
    for suggestion in suggestions:
        print(f"  - {suggestion}")
    
    print("\n" + "=" * 60)
    print("✓ Workflow completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
