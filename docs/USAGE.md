# Usage Guide

## Installation

```bash
# Clone repository
git clone <repo-url>
cd agent-reliability-benchmark

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env and add your OPENROUTER_API_KEY
```

## Quick Start

### Run Full Benchmark

```bash
# Run all scenarios with all modes
python main.py

# Run specific scenarios
python main.py --scenarios insurance

# Run specific modes
python main.py --modes rag rag_fewshot

# Use different model
python main.py --model anthropic/claude-3-opus

# Custom output directory
python main.py --output my_results/
```

### Run Single Scenario

```bash
python examples/run_single_scenario.py
```

## Programmatic Usage

### Basic Example

```python
from experiments.runner import ExperimentRunner

# Create runner
runner = ExperimentRunner(
    model="anthropic/claude-3.5-sonnet",
    scenarios=["insurance", "itsm"]
)

# Run all modes
results = runner.run_all_modes()

# Save and visualize
results.save("results/")
results.plot("results/")
```

### Run Single Mode

```python
from scenarios import insurance_scenario
from router import RAGFewshotRouter
from eval.evaluator import Evaluator

# Setup
router = RAGFewshotRouter(model="anthropic/claude-3.5-sonnet")
evaluator = Evaluator()

# Run scenario
conversation_history = []
turn_results = []

for turn in insurance_scenario.turns:
    response = router.route(
        user_message=turn.user_message,
        conversation_history=conversation_history
    )
    
    turn_result = evaluator.evaluate_turn(turn, response)
    turn_results.append(turn_result)
    
    # Update history
    conversation_history.append(...)

# Evaluate
scenario_result = evaluator.evaluate_scenario(
    insurance_scenario,
    turn_results,
    mode="rag_fewshot"
)

print(f"Accuracy: {scenario_result.accuracy:.2%}")
```

## Adding Custom Content

### Add Custom Scenario

```python
from scenarios.base import Scenario, Turn, ExpectedCall

my_scenario = Scenario(
    name="my_workflow",
    description="Custom workflow",
    domain="custom",
    turns=[
        Turn(
            turn_number=1,
            user_message="Do something",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="my_tool",
                arguments={"param": "value"}
            )
        ),
        # ... more turns
    ]
)

# Register
from scenarios import SCENARIOS
SCENARIOS["my_workflow"] = my_scenario
```

### Add Custom Tools

```python
from tools.catalog import Tool

my_tool = Tool(
    name="my_tool",
    description="Does something useful",
    domain="custom",
    parameters={
        "param1": "string",
        "param2": "number"
    },
    examples=["Example usage"]
)

# Add to catalog
from tools.catalog import ToolCatalog
catalog = ToolCatalog()
catalog.tools[my_tool.name] = my_tool
```

### Add Few-Shot Examples

```python
from retriever.example_store import Example, ExampleStore

store = ExampleStore()
store.add_example(Example(
    user_message="Create a new ticket",
    tool_name="create_ticket",
    arguments={"priority": "high"},
    context="Starting new workflow"
))
```

## Output Files

After running, check `results/` directory:

- `results.json`: Detailed results with per-turn data
- `summary.csv`: Summary metrics table
- `turn_accuracy.png`: Turn-by-turn accuracy curves
- `overall_accuracy.png`: Overall accuracy comparison
- `max_turns.png`: Max turns at 80% threshold

## Testing

```bash
# Run tests
pytest tests/

# Run specific test
pytest tests/test_evaluator.py

# With coverage
pytest --cov=. tests/
```

## Troubleshooting

### API Key Issues

```bash
# Check if key is set
echo $OPENROUTER_API_KEY

# Set temporarily
export OPENROUTER_API_KEY="your-key"

# Set permanently (add to ~/.zshrc or ~/.bashrc)
echo 'export OPENROUTER_API_KEY="your-key"' >> ~/.zshrc
```

### Model Not Found

Check available models at: https://openrouter.ai/models

### Low Accuracy

- Check if tool definitions match scenario expectations
- Review policy documents for clarity
- Adjust retrieval parameters in `config.py`
- Try different models
