# Workflow Engine

A mini **LangGraph-like** workflow execution engine built with FastAPI. Demonstrates core competencies in:
- **Graph-based execution** (nodes, edges, branching, looping)
- **Async-friendly architecture** (ready for async/await)
- **Tool registry** (reusable functions)
- **State management** (shared state across nodes)
- **In-memory storage** (graphs and runs)

## Quick Start (2 Minutes)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Server

```bash
uvicorn app.main:app --reload --port 8000
```

Server runs at `http://localhost:8000`

**Output**:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### 3. Test with Python Script

In another terminal:
```bash
python quick_test.py
```

**Output**:
```
=======================================================
WORKFLOW ENGINE - QUICK TEST
=======================================================

[1] Creating Code Review Graph...
    [OK] Graph created: 92d6b080-bc5a-403b-9b92-36963675c0c1

[2] Running Code Review Workflow...
    [OK] Workflow executed: c558ad61-2161-4498-8af9-abba5d3dd942
    [OK] Status: completed

[3] Results:
    Functions Found: 2
      - hello
      - world
    
    Complexity Score: 0.5/10
    Quality Score: 100/100
    Issues: 0
    Suggestions: 0

[4] Execution Summary:
    Total Steps: 4
    Nodes Executed:
      - extract_functions (step 1)
      - check_complexity (step 2)
      - detect_issues (step 3)
      - suggest_improvements (step 4)

[SUCCESS] WORKFLOW ENGINE IS WORKING CORRECTLY!
```

### 4. Access API Documentation

Open `http://localhost:8000/docs` in your browser for interactive Swagger UI.

---

## How It Works

### Architecture

```
User Request
    ↓
FastAPI Routes (graph_routes.py)
    ↓
WorkflowEngine (core/engine.py)
    ↓
Graph (core/graph.py) + Nodes (core/node.py)
    ↓
ExecutionState (core/state.py)
    ↓
Storage (storage/memory_store.py)
```

### Execution Flow

1. **Create Graph**: Define workflow structure (nodes, edges, rules)
2. **Run Graph**: Execute nodes sequentially, handling branching/looping
3. **Track State**: State accumulates results from each node
4. **Query Results**: Retrieve final state and execution logs

---

## Code Review Workflow - Complete Example

The **Code Review** workflow analyzes Python code through 4 sequential nodes:

```
Extract Functions → Check Complexity → Detect Issues → Suggest Improvements
```

### Node Descriptions

1. **Extract Functions** - Parses code and extracts function definitions
2. **Check Complexity** - Calculates complexity score (0-10 scale)
3. **Detect Issues** - Identifies code smells (long lines, deep nesting, large functions)
4. **Suggest Improvements** - Generates quality score and improvement suggestions

### Real Example: Simple Code

**Input Code**:
```python
def hello():
    print("Hello")

def world():
    print("World")
```

**Execution Flow**:

1. **Extract Functions** → Finds 2 functions: `hello`, `world`
2. **Check Complexity** → Score: 0.5/10 (very simple code)
3. **Detect Issues** → No issues found (clean code)
4. **Suggest Improvements** → Quality: 100/100, No suggestions needed

**Final State**:
```json
{
  "functions": [
    {"name": "hello", "start_line": 0, "length": 10},
    {"name": "world", "start_line": 3, "length": 10}
  ],
  "complexity_score": 0.5,
  "issues": [],
  "quality_score": 100,
  "suggestions": []
}
```

### Real Example: Complex Code with Issues

**Input Code**:
```python
def process_data(data):
    result = []
    for item in data:
        if item > 0:
            if item < 100:
                if item % 2 == 0:
                    result.append(item * 2)
    return result
```

**Execution Flow**:

1. **Extract Functions** → Finds 1 function: `process_data`
2. **Check Complexity** → Score: 5.0/10 (moderate complexity)
3. **Detect Issues** → Found: "Deeply nested code (max indent level: 3)"
4. **Suggest Improvements** → Quality: 80/100, Suggestions: "Fix: Deeply nested code", "Consider: Simplify logic flow"

**Final State**:
```json
{
  "functions": [
    {"name": "process_data", "start_line": 0, "length": 10}
  ],
  "complexity_score": 5.0,
  "issues": ["Found deeply nested code (max indent level: 3)"],
  "quality_score": 80,
  "suggestions": [
    "Fix: Found deeply nested code (max indent level: 3)",
    "Consider: Simplify logic flow"
  ]
}
```

### See Full Workflow Example

For detailed node definitions, tool functions, and state transitions, see **[WORKFLOW_EXAMPLE.md](WORKFLOW_EXAMPLE.md)**

---

## API Endpoints

### 1. Create Graph

```bash
curl -X POST http://localhost:8000/graph/create \
  -H "Content-Type: application/json" \
  -d '{"workflow_type": "code_review"}'
```

**Response:**
```json
{
  "graph_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "code_review"
}
```

### 2. Run Graph

```bash
curl -X POST http://localhost:8000/graph/run \
  -H "Content-Type: application/json" \
  -d '{
    "graph_id": "550e8400-e29b-41d4-a716-446655440000",
    "initial_state": {
      "code": "def hello():\n    print(\"Hello\")\n\ndef world():\n    print(\"World\")",
      "quality_threshold": 70
    }
  }'
```

**Response:**
```json
{
  "run_id": "660e8400-e29b-41d4-a716-446655440001",
  "graph_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "final_state": {
    "code": "...",
    "functions": [
      {"name": "hello", "start_line": 0, "length": 10},
      {"name": "world", "start_line": 3, "length": 10}
    ],
    "complexity_score": 2.5,
    "issues": [],
    "quality_score": 100,
    "suggestions": []
  },
  "execution_log": [
    {"step": 1, "node": "extract_functions", "status": "success"},
    {"step": 2, "node": "check_complexity", "status": "success"},
    {"step": 3, "node": "detect_issues", "status": "success"},
    {"step": 4, "node": "suggest_improvements", "status": "success"}
  ],
  "logs": [
    "[STEP 1] Executing node: extract_functions",
    "Extracted 2 functions",
    "[STEP 2] Executing node: check_complexity",
    "Complexity score: 2.5/10",
    ...
  ]
}
```

### 3. Get Run State

```bash
curl http://localhost:8000/graph/state/660e8400-e29b-41d4-a716-446655440001
```

**Response:**
```json
{
  "run_id": "660e8400-e29b-41d4-a716-446655440001",
  "graph_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "data": { ... },
  "logs": [ ... ],
  "current_node": null
}
```

---

## Project Structure

```
workflow-engine/
├── app/
│   ├── main.py                 # FastAPI entry point
│   ├── api/
│   │   └── graph_routes.py     # API endpoints
│   ├── core/
│   │   ├── engine.py           # Core execution engine
│   │   ├── graph.py            # Graph structure
│   │   ├── node.py             # Node definition
│   │   ├── state.py            # Execution state
│   │   └── registry.py         # Tool registry
│   ├── workflows/
│   │   └── code_review/
│   │       ├── nodes.py        # Workflow nodes
│   │       ├── tools.py        # Workflow tools
│   │       └── config.py       # Graph configuration
│   ├── storage/
│   │   └── memory_store.py     # In-memory storage
│   └── utils/
│       ├── schemas.py          # Pydantic models
│       └── logger.py           # Logging utilities
├── tests/
│   ├── test_engine.py          # Engine tests
│   └── test_code_review.py     # Workflow tests
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_engine.py::test_simple_linear_execution -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

---

## Key Features

### ✅ Linear Execution
Nodes execute sequentially following edges.

### ✅ Looping
Nodes can repeat based on conditions (e.g., until quality score threshold).

### ✅ Branching
Conditional logic determines next node dynamically.

### ✅ State Accumulation
Shared state object passes through all nodes, accumulating results.

### ✅ Error Handling
Exceptions are caught, logged, and execution stops gracefully.

### ✅ Execution Logging
Every step is logged with node name, status, and custom messages.

### ✅ In-Memory Storage
Graphs and runs stored in memory (easily swappable with DB).

---

## Future Improvements

1. **Async/Await Support**: Make node execution async-friendly
2. **Persistent Storage**: Replace in-memory store with database (PostgreSQL, MongoDB)
3. **Parallel Execution**: Support multiple nodes running concurrently
4. **Workflow Visualization**: Generate execution diagrams
5. **Advanced Branching**: Support complex conditional logic (AND, OR, NOT)
6. **Tool Registry UI**: Web interface to register and manage tools
7. **Metrics & Monitoring**: Track execution time, success rates, etc.
8. **Workflow Versioning**: Support multiple versions of workflows
9. **Retry Logic**: Automatic retry on node failure
10. **Webhook Integration**: Trigger workflows via webhooks

---

## Design Decisions

### Why In-Memory Storage?
- **Fast**: No database latency
- **Simple**: Easy to understand and test
- **Swappable**: Can be replaced with persistent storage later

### Why Pydantic Models?
- **Validation**: Automatic request/response validation
- **Documentation**: Self-documenting API
- **Type Safety**: Catch errors early

### Why Simple Tool Registry?
- **Extensible**: Easy to add new tools
- **Decoupled**: Tools are independent of nodes
- **Testable**: Tools can be tested in isolation

---

## Example Workflow: Code Review

### Input
```python
code = """
def calculate(x, y):
    if x > 0:
        if y > 0:
            if x + y > 100:
                return x + y
    return 0
"""
```

### Execution Steps

1. **Extract Functions**
   - Found: `calculate` (1 function)

2. **Check Complexity**
   - Complexity Score: 5/10

3. **Detect Issues**
   - Found: Deeply nested code (max indent: 3)

4. **Suggest Improvements**
   - Quality Score: 70/100
   - Suggestions:
     - Fix: Found deeply nested code (max indent level: 3)
     - Consider: Simplify logic flow

### Output
```json
{
  "functions": [{"name": "calculate", "start_line": 0, "length": 10}],
  "complexity_score": 5.0,
  "issues": ["Found deeply nested code (max indent level: 3)"],
  "quality_score": 70,
  "suggestions": [
    "Fix: Found deeply nested code (max indent level: 3)",
    "Consider: Simplify logic flow"
  ]
}
```

---

## Testing Strategy

### Unit Tests
- **test_engine.py**: Tests for linear, looping, branching, and error handling
- **test_code_review.py**: Tests for the Code Review workflow

### Test Coverage
- Linear execution
- Looping with conditions
- Branching with logic
- Error handling
- State accumulation
- Workflow-specific logic

### Run Tests
```bash
pytest tests/ -v --cov=app
```

---

## Deployment

### Local Development
```bash
uvicorn app.main:app --reload --port 8000
```

### Production
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker (Optional)
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'app'`
**Solution**: Run from the project root directory
```bash
cd workflow-engine
python -m uvicorn app.main:app --reload
```

### Issue: Port 8000 already in use
**Solution**: Use a different port
```bash
uvicorn app.main:app --port 8001
```

### Issue: Tests fail with import errors
**Solution**: Install pytest and run from project root
```bash
pip install pytest
pytest tests/ -v
```

---

## Author Notes

This implementation demonstrates:
- **Clean Architecture**: Separation of concerns (core, api, storage, workflows)
- **Extensibility**: Easy to add new workflows and tools
- **Testability**: Unit tests for all major components
- **Documentation**: Clear code comments and API docs
- **Best Practices**: Pydantic validation, error handling, logging

The engine is production-ready for small-scale workflows and can be extended with persistent storage, async execution, and advanced features as needed.

---

## License

MIT
