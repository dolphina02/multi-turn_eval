# Quick Start Guide

Get up and running in 5 minutes.

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Set API Key

```bash
# Get your key from https://openrouter.ai/keys
export OPENROUTER_API_KEY="sk-or-v1-..."

# Or add to your shell profile for persistence
echo 'export OPENROUTER_API_KEY="sk-or-v1-..."' >> ~/.zshrc
```

## 3. Verify Setup

```bash
python verify_setup.py
```

Expected output:
```
✓ Dependencies
✓ Imports
✓ Scenarios
✓ Tools
✓ Policies
✓ Examples
✓ Configuration
```

## 4. Run Your First Benchmark

### Option A: Full Benchmark (All Modes)

```bash
python main.py
```

This runs both scenarios (insurance + ITSM) across all 4 modes:
- prompt_only
- policy_only
- rag
- rag_fewshot

**Time:** ~5-10 minutes
**Cost:** ~$0.50-1.00 (depending on model)

### Option B: Quick Test (Single Mode)

```bash
python main.py --scenarios insurance --modes rag_fewshot
```

**Time:** ~1-2 minutes
**Cost:** ~$0.10-0.20

### Option C: Single Scenario Example

```bash
python examples/run_single_scenario.py
```

**Time:** ~30 seconds
**Cost:** ~$0.05

## 5. View Results

```bash
ls results/
```

You'll find:
- `results.json` - Detailed per-turn results
- `summary.csv` - Summary metrics table
- `turn_accuracy.png` - Accuracy curves
- `overall_accuracy.png` - Mode comparison
- `max_turns.png` - Sustained accuracy

### View Summary

```bash
cat results/summary.csv
```

Example output:
```csv
scenario,mode,accuracy,correct_turns,total_turns,max_turn_at_80pct,avg_confidence
insurance,prompt_only,0.714,5,7,3,0.82
insurance,policy_only,0.857,6,7,5,0.87
insurance,rag,0.857,6,7,6,0.89
insurance,rag_fewshot,1.0,7,7,7,0.94
```

### View Plots

```bash
open results/turn_accuracy.png
open results/overall_accuracy.png
```

## 6. Interpret Results

### Key Metrics

**Accuracy**: % of turns with correct tool + arguments
- 1.0 = Perfect (100%)
- 0.8 = Good (80%)
- < 0.7 = Needs improvement

**Max Turn at 80%**: How many turns maintained ≥80% accuracy
- Higher = Better sustained performance
- 7/7 = Perfect throughout
- 3/7 = Degraded after turn 3

**Avg Confidence**: How confident the model was
- > 0.9 = Very confident
- 0.7-0.9 = Moderately confident
- < 0.7 = Uncertain

### Expected Results

**Prompt-only**: 60-75% accuracy, degrades after 3-4 turns
**Policy-only**: 70-85% accuracy, degrades after 4-5 turns
**RAG**: 80-90% accuracy, degrades after 5-6 turns
**RAG + Few-shot**: 90-100% accuracy, maintains throughout

## 7. Next Steps

### Add Your Own Scenario

```bash
# Copy example
cp examples/add_custom_scenario.py my_scenario.py

# Edit to define your workflow
# Then run
python my_scenario.py
```

### Add Your Own Tools

```bash
# Copy example
cp examples/add_custom_tools.py my_tools.py

# Edit to define your tools
# Then integrate into catalog
```

### Run Tests

```bash
pytest tests/ -v
```

### Read Documentation

- `docs/USAGE.md` - Detailed usage guide
- `docs/ARCHITECTURE.md` - System design
- `docs/METRICS.md` - Evaluation metrics
- `PROJECT_OVERVIEW.md` - Complete overview

## Troubleshooting

### "OPENROUTER_API_KEY not set"

```bash
export OPENROUTER_API_KEY="your-key-here"
```

### "Module not found"

```bash
pip install -r requirements.txt
```

### "API Error"

Check your API key is valid:
```bash
echo $OPENROUTER_API_KEY
```

Try a different model:
```bash
python main.py --model anthropic/claude-3-haiku
```

### Low Accuracy

This is expected for prompt-only mode. Try RAG modes:
```bash
python main.py --modes rag rag_fewshot
```

## Common Commands

```bash
# Full benchmark
python main.py

# Specific scenario
python main.py --scenarios insurance

# Specific modes
python main.py --modes rag rag_fewshot

# Different model
python main.py --model anthropic/claude-3-opus

# Custom output directory
python main.py --output my_results/

# Verify setup
python verify_setup.py

# Run tests
pytest tests/

# Single scenario example
python examples/run_single_scenario.py
```

## Cost Estimation

Approximate costs per run (using Claude 3.5 Sonnet):

- **Single scenario, single mode**: $0.05-0.10
- **Single scenario, all modes**: $0.20-0.40
- **All scenarios, all modes**: $0.50-1.00

Costs vary by:
- Model choice (Haiku cheaper, Opus more expensive)
- Scenario length (more turns = higher cost)
- Number of modes tested

## Support

- **Documentation**: Check `docs/` folder
- **Examples**: Check `examples/` folder
- **Issues**: Open GitHub issue
- **Questions**: Start a discussion

---

**Ready to benchmark? Run `python main.py` now!**
