# Quick Start Guide

## Setup (2 minutes)

```bash
# 1. Navigate to project
cd workflow-engine

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run server
uvicorn app.main:app --reload --port 8000
```

Server is now running at `http://localhost:8000`

---

## Test the API (5 minutes)

### Step 1: Create a Code Review Graph

```bash
curl -X POST http://localhost:8000/graph/create \
  -H "Content-Type: application/json" \
  -d '{"workflow_type": "code_review"}'
```

**Save the `graph_id` from the response** (you'll need it next)

Example response:
```json
{
  "graph_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "code_review"
}
```

### Step 2: Run the Graph with Sample Code

Replace `GRAPH_ID` with the ID from Step 1:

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

**Save the `run_id` from the response**

Example response:
```json
{
  "run_id": "660e8400-e29b-41d4-a716-446655440001",
  "graph_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "final_state": {
    "code": "...",
    "functions": [...],
    "complexity_score": 2.5,
    "issues": [],
    "quality_score": 100,
    "suggestions": []
  },
  "execution_log": [...],
  "logs": [...]
}
```

### Step 3: Check Run State

Replace `RUN_ID` with the ID from Step 2:

```bash
curl http://localhost:8000/graph/state/660e8400-e29b-41d4-a716-446655440001
```

---

## Run Tests

```bash
# Install pytest (if not already installed)
pip install pytest

# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_engine.py::test_simple_linear_execution -v
```

---

## View API Documentation

Open your browser and go to:
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

---

## What Happened?

The workflow executed 4 nodes in sequence:

1. **Extract Functions** → Found function definitions in the code
2. **Check Complexity** → Calculated complexity score
3. **Detect Issues** → Identified code smells
4. **Suggest Improvements** → Generated quality score and suggestions

The workflow loops back to step 4 if `quality_score < quality_threshold`.

---

## Next Steps

- Modify the code in the `initial_state` to see different results
- Change `quality_threshold` to trigger looping
- Read `README.md` for detailed documentation
- Explore the code in `app/workflows/code_review/` to understand the workflow
- Add new workflows following the same pattern

---

## Troubleshooting

**Port 8000 already in use?**
```bash
uvicorn app.main:app --port 8001
```

**Import errors?**
```bash
# Make sure you're in the project root
cd workflow-engine
python -m uvicorn app.main:app --reload
```

**Tests fail?**
```bash
# Install test dependencies
pip install pytest
pytest tests/ -v
```

---

## Project Structure at a Glance

```
app/
├── main.py              ← FastAPI app entry point
├── api/
│   └── graph_routes.py  ← API endpoints
├── core/
│   ├── engine.py        ← Execution engine (the heart)
│   ├── graph.py         ← Graph structure
│   ├── node.py          ← Node definition
│   ├── state.py         ← Shared state
│   └── registry.py      ← Tool registry
├── workflows/
│   └── code_review/     ← Example workflow
│       ├── nodes.py     ← Workflow nodes
│       ├── tools.py     ← Reusable tools
│       └── config.py    ← Graph configuration
├── storage/
│   └── memory_store.py  ← In-memory storage
└── utils/
    ├── schemas.py       ← Pydantic models
    └── logger.py        ← Logging utilities
```

---

## Key Concepts

- **Graph**: Blueprint of workflow (nodes + edges)
- **Node**: Single step that executes a function
- **State**: Shared object that accumulates results
- **Engine**: Orchestrates execution (handles looping, branching)
- **Tool**: Reusable function that nodes can call
- **Run**: Single execution of a graph with initial state

---

Enjoy! 🚀
