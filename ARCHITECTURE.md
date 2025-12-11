# Architecture Guide

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         FastAPI Application                      │
│                         (app/main.py)                            │
└────────────────────────────┬────────────────────────────────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
        ┌───────▼────────┐      ┌────────▼──────────┐
        │  API Routes    │      │  Health Check     │
        │ (graph_routes) │      │  Root Endpoint    │
        └───────┬────────┘      └───────────────────┘
                │
    ┌───────────┼───────────┐
    │           │           │
    │           │           │
┌───▼──┐  ┌────▼────┐  ┌───▼──────┐
│POST  │  │POST     │  │GET       │
│/graph│  │/graph   │  │/graph/   │
│/create   │/run    │  │state/{id}│
└───┬──┘  └────┬────┘  └───┬──────┘
    │          │           │
    └──────────┼───────────┘
               │
        ┌──────▼──────────┐
        │ WorkflowEngine  │
        │  (core/engine)  │
        └──────┬──────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
┌───▼──┐  ┌───▼──┐  ┌────▼────┐
│Graph │  │Node  │  │State    │
│      │  │      │  │         │
└───┬──┘  └───┬──┘  └────┬────┘
    │         │          │
    │         │          │
    └─────────┼──────────┘
              │
        ┌─────▼──────────┐
        │  MemoryStore   │
        │  (storage)     │
        │                │
        ├─ GraphStore    │
        └─ RunStore      │
```

---

## Execution Flow

```
User Request
    │
    ▼
┌──────────────────────────────────┐
│ POST /graph/create               │
│ {workflow_type: "code_review"}   │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ Create Graph from config         │
│ (create_code_review_graph)       │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ Save Graph to GraphStore         │
│ Return graph_id                  │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ POST /graph/run                  │
│ {graph_id, initial_state}        │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ Retrieve Graph from GraphStore   │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ Create ExecutionState            │
│ Populate with initial_state      │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ engine.run(graph, state)         │
└──────────────────────────────────┘
    │
    ├─────────────────────────────────┐
    │ For each step:                  │
    │                                 │
    │ 1. Get current node             │
    │ 2. Execute node.func(state)     │
    │ 3. Update state with results    │
    │ 4. Log execution                │
    │ 5. Check loop condition         │
    │    - If true: repeat same node  │
    │    - If false: continue         │
    │ 6. Get next node (branching)    │
    │ 7. Move to next node            │
    │                                 │
    └─────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ Return final_state, exec_log     │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ Save Run to RunStore             │
│ Return run_id                    │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ GET /graph/state/{run_id}        │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ Retrieve Run from RunStore       │
│ Return StateResponse             │
└──────────────────────────────────┘
```

---

## Code Review Workflow Graph

```
                    ┌─────────────────────────┐
                    │  extract_functions     │
                    │  (Node 1)               │
                    │                         │
                    │ Input: code             │
                    │ Output: functions[]     │
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │  check_complexity       │
                    │  (Node 2)               │
                    │                         │
                    │ Input: functions[]      │
                    │ Output: complexity_score│
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │  detect_issues          │
                    │  (Node 3)               │
                    │                         │
                    │ Input: code, functions[]│
                    │ Output: issues[]        │
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │  suggest_improvements   │
                    │  (Node 4)               │
                    │                         │
                    │ Input: issues[], score  │
                    │ Output: suggestions,    │
                    │         quality_score   │
                    └────────────┬────────────┘
                                 │
                    ┌────────────┴──────────┐
                    │                       │
                    ▼                       ▼
        ┌──────────────────────┐   ┌──────────────────────┐
        │ quality_score >= 70? │   │ quality_score < 70?  │
        │                      │   │                      │
        │ YES → DONE           │   │ NO → LOOP BACK       │
        └──────────────────────┘   └──────────────────────┘
                                            │
                                            └──────┐
                                                   │
                                    ┌──────────────▼──────┐
                                    │ Repeat Node 4       │
                                    │ (suggest_improvements)
                                    └─────────────────────┘
```

---

## State Flow Through Nodes

```
Initial State:
{
  "code": "def hello(): ...",
  "quality_threshold": 70,
  "logs": []
}

After Node 1 (extract_functions):
{
  "code": "def hello(): ...",
  "quality_threshold": 70,
  "functions": [
    {"name": "hello", "start_line": 0, "length": 10}
  ],
  "logs": ["Extracted 1 functions"]
}

After Node 2 (check_complexity):
{
  "code": "...",
  "quality_threshold": 70,
  "functions": [...],
  "complexity_score": 2.5,
  "logs": ["Extracted 1 functions", "Complexity score: 2.5/10"]
}

After Node 3 (detect_issues):
{
  "code": "...",
  "quality_threshold": 70,
  "functions": [...],
  "complexity_score": 2.5,
  "issues": [],
  "logs": ["...", "No major issues detected"]
}

After Node 4 (suggest_improvements):
{
  "code": "...",
  "quality_threshold": 70,
  "functions": [...],
  "complexity_score": 2.5,
  "issues": [],
  "suggestions": [],
  "quality_score": 100,
  "logs": ["...", "Quality score: 100/100"]
}

Loop Check: quality_score (100) >= threshold (70)? YES → DONE
```

---

## Component Interactions

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Routes                           │
│              (graph_routes.py)                              │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ POST /graph/create                                  │   │
│  │ - Calls create_code_review_graph()                  │   │
│  │ - Saves to store.graphs                             │   │
│  │ - Returns graph_id                                  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ POST /graph/run                                     │   │
│  │ - Gets graph from store.graphs                      │   │
│  │ - Creates ExecutionState                            │   │
│  │ - Calls engine.run(graph, state)                    │   │
│  │ - Saves run to store.runs                           │   │
│  │ - Returns run_id                                    │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ GET /graph/state/{run_id}                           │   │
│  │ - Gets run from store.runs                          │   │
│  │ - Returns StateResponse                             │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
         │                    │                    │
         │                    │                    │
         ▼                    ▼                    ▼
    ┌─────────┐          ┌──────────┐        ┌──────────┐
    │ Workflows          │ Engine   │        │ Storage  │
    │                    │          │        │          │
    │ code_review/       │ run()    │        │ graphs   │
    │ ├─ nodes.py        │ ├─ loop  │        │ runs     │
    │ ├─ tools.py        │ ├─ branch│        │          │
    │ └─ config.py       │ └─ error │        │          │
    │                    │          │        │          │
    └─────────────────────┴──────────┘        └──────────┘
         │                    │                    │
         └────────────────────┼────────────────────┘
                              │
                    ┌─────────▼──────────┐
                    │  ExecutionState    │
                    │                    │
                    │ - data (dict)      │
                    │ - logs (list)      │
                    │ - status (str)     │
                    │ - current_node     │
                    └────────────────────┘
```

---

## File Dependencies

```
app/main.py
    └── app/api/graph_routes.py
        ├── app/core/engine.py
        │   ├── app/core/graph.py
        │   │   ├── app/core/node.py
        │   │   └── app/core/state.py
        │   └── app/core/state.py
        ├── app/storage/memory_store.py
        │   ├── app/core/graph.py
        │   └── app/core/state.py
        ├── app/workflows/__init__.py
        │   └── app/workflows/code_review/config.py
        │       ├── app/core/graph.py
        │       ├── app/core/node.py
        │       └── app/workflows/code_review/nodes.py
        │           └── app/workflows/code_review/tools.py
        └── app/utils/schemas.py
```

---

## Data Flow Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                      Client Request                          │
│                                                              │
│  POST /graph/create                                          │
│  {workflow_type: "code_review"}                              │
└──────────────────────────────────────────────────────────────┘
                            │
                            ▼
                ┌───────────────────────┐
                │ create_code_review_   │
                │ graph()               │
                │                       │
                │ Returns: Graph object │
                └───────────┬───────────┘
                            │
                            ▼
                ┌───────────────────────┐
                │ store.graphs.save()   │
                │                       │
                │ Returns: graph_id     │
                └───────────┬───────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │ Response: {graph_id, name}            │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │ POST /graph/run                       │
        │ {graph_id, initial_state}             │
        └───────────────────────────────────────┘
                            │
                            ▼
                ┌───────────────────────┐
                │ store.graphs.get()    │
                │                       │
                │ Returns: Graph object │
                └───────────┬───────────┘
                            │
                            ▼
            ┌───────────────────────────────┐
            │ ExecutionState()              │
            │ .update(initial_state)        │
            │                               │
            │ Returns: ExecutionState       │
            └───────────┬───────────────────┘
                        │
                        ▼
            ┌───────────────────────────────┐
            │ engine.run(graph, state)      │
            │                               │
            │ Returns: (state, exec_log)    │
            └───────────┬───────────────────┘
                        │
                        ▼
            ┌───────────────────────────────┐
            │ store.runs.save()             │
            │                               │
            │ Returns: run_id               │
            └───────────┬───────────────────┘
                        │
                        ▼
        ┌───────────────────────────────────────┐
        │ Response: {run_id, status, final_state}
        └───────────────────────────────────────┘
                        │
                        ▼
        ┌───────────────────────────────────────┐
        │ GET /graph/state/{run_id}             │
        └───────────────────────────────────────┘
                        │
                        ▼
            ┌───────────────────────────────┐
            │ store.runs.get(run_id)        │
            │                               │
            │ Returns: Run object           │
            └───────────┬───────────────────┘
                        │
                        ▼
        ┌───────────────────────────────────────┐
        │ Response: StateResponse               │
        │ {run_id, status, data, logs}          │
        └───────────────────────────────────────┘
```

---

## Error Handling Flow

```
┌──────────────────────────────────┐
│ engine.run(graph, state)         │
└──────────────────────────────────┘
        │
        ▼
    ┌─────────────────────────┐
    │ For each node:          │
    │                         │
    │ try:                    │
    │   node.execute(state)   │
    │ except Exception as e:  │
    │   state.log(ERROR)      │
    │   state.status = failed │
    │   break                 │
    └─────────────────────────┘
        │
        ├─ Success ──────────┐
        │                    │
        ▼                    ▼
    Continue            Status: failed
    to next node        Logs: [ERROR]
                        Return state
```

---

## Looping Mechanism

```
┌────────────────────────────────────┐
│ Execute Node 4                     │
│ (suggest_improvements)             │
└────────────────────────────────────┘
        │
        ▼
┌────────────────────────────────────┐
│ Check loop_condition()             │
│                                    │
│ should_refine(state):              │
│   return quality_score < threshold │
└────────────────────────────────────┘
        │
        ├─ True ─────────────┐
        │                    │
        ▼                    ▼
    Loop back to       Continue to
    Node 4             next node
    (repeat)           (or end)
```

---

## Storage Architecture

```
┌──────────────────────────────────────────────┐
│         MemoryStore                          │
│                                              │
│  ┌────────────────────────────────────────┐  │
│  │ GraphStore                             │  │
│  │                                        │  │
│  │ _graphs: Dict[str, Graph]              │  │
│  │                                        │  │
│  │ Methods:                               │  │
│  │ - save(graph) → graph_id               │  │
│  │ - get(graph_id) → Graph                │  │
│  │ - list_all() → Dict[id, name]          │  │
│  └────────────────────────────────────────┘  │
│                                              │
│  ┌────────────────────────────────────────┐  │
│  │ RunStore                               │  │
│  │                                        │  │
│  │ _runs: Dict[str, Run]                  │  │
│  │                                        │  │
│  │ Methods:                               │  │
│  │ - save(graph_id, state, log) → run_id  │  │
│  │ - get(run_id) → Run                    │  │
│  │ - update_state(run_id, state)          │  │
│  │ - list_all() → Dict[id, status]        │  │
│  └────────────────────────────────────────┘  │
└──────────────────────────────────────────────┘
```

---

## Request/Response Cycle

```
Client                          Server
  │                               │
  ├─ POST /graph/create ─────────►│
  │                               │ create_code_review_graph()
  │                               │ store.graphs.save()
  │◄─ {graph_id, name} ───────────┤
  │                               │
  ├─ POST /graph/run ────────────►│
  │   {graph_id, initial_state}   │ store.graphs.get()
  │                               │ ExecutionState()
  │                               │ engine.run()
  │                               │ store.runs.save()
  │◄─ {run_id, status, ...} ──────┤
  │                               │
  ├─ GET /graph/state/{run_id} ──►│
  │                               │ store.runs.get()
  │◄─ {run_id, status, data, ...}─┤
  │                               │
```

---

This architecture ensures:
- ✅ **Separation of Concerns**: Each component has a single responsibility
- ✅ **Extensibility**: Easy to add new workflows and tools
- ✅ **Testability**: Components can be tested in isolation
- ✅ **Maintainability**: Clear dependencies and data flow
- ✅ **Scalability**: In-memory storage can be replaced with persistent DB
