# Architecture

## Overview

The Agent Reliability Benchmark is designed as a modular, extensible framework for evaluating LLM tool-calling accuracy in multi-turn conversations.

## Components

### 1. Scenarios (`scenarios/`)

Defines multi-turn conversation scenarios with expected tool calls.

- `base.py`: Core data models (Scenario, Turn, ExpectedCall)
- `insurance.py`: Insurance claim processing scenario
- `itsm.py`: IT service management scenario

**Key Classes:**
- `Scenario`: Container for multi-turn conversation
- `Turn`: Single conversation turn with expected behavior
- `ExpectedCall`: Expected tool name and arguments

### 2. Tools (`tools/`)

Tool catalog and policy management.

- `catalog.py`: Tool definitions and registry
- `policy.py`: Tool usage policies and guidelines

**Key Classes:**
- `Tool`: Tool definition with parameters and examples
- `ToolCatalog`: Central registry of all tools
- `PolicyDocument`: Policy documents for tool usage

### 3. Retriever (`retriever/`)

RAG retrieval engine for tools, policies, and examples.

- `simple_retriever.py`: Keyword-based retrieval
- `example_store.py`: Few-shot example storage and retrieval

**Key Classes:**
- `SimpleRetriever`: Keyword matching for tools/policies
- `ExampleStore`: Few-shot example management

### 4. Router (`router/`)

LLM-based routing implementations for different modes.

- `base.py`: Router interface and data models
- `prompt_router.py`: Prompt-only baseline
- `policy_router.py`: Prompt + policy documents
- `rag_router.py`: RAG-enhanced routing
- `rag_fewshot_router.py`: RAG + few-shot examples

**Key Classes:**
- `Router`: Abstract base class
- `RouterResponse`: Routing decision output
- Mode-specific implementations

### 5. Evaluation (`eval/`)

Accuracy measurement and metrics.

- `evaluator.py`: Turn and scenario evaluation logic

**Key Classes:**
- `Evaluator`: Evaluates router decisions
- `TurnResult`: Per-turn evaluation result
- `ScenarioResult`: Aggregated scenario metrics

### 6. Experiments (`experiments/`)

Experiment orchestration and result management.

- `runner.py`: Runs experiments across modes and scenarios

**Key Classes:**
- `ExperimentRunner`: Orchestrates benchmark runs
- `ExperimentResults`: Result storage and visualization

## Data Flow

```
User Message
    ↓
Router (with mode-specific context)
    ↓
RouterResponse (decision, tool, args, confidence)
    ↓
Evaluator (compare with expected)
    ↓
TurnResult (correctness metrics)
    ↓
ScenarioResult (aggregated metrics)
    ↓
ExperimentResults (cross-mode comparison)
```

## Extension Points

### Adding New Scenarios

1. Create scenario in `scenarios/`
2. Define turns with expected calls
3. Register in `scenarios/__init__.py`

### Adding New Tools

1. Define tool in `tools/catalog.py`
2. Add to `ToolCatalog._load_default_tools()`
3. Update policy documents if needed

### Adding New Router Modes

1. Subclass `Router` in `router/`
2. Implement `route()` method
3. Register in `config.MODES`

### Improving Retrieval

1. Replace `SimpleRetriever` with embedding-based retrieval
2. Implement semantic similarity scoring
3. Add reranking logic

## Configuration

All configuration in `config.py`:
- API settings
- Retrieval parameters
- Evaluation thresholds
- Experiment modes
