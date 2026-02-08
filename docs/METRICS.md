# Metrics and Evaluation

## Core Metrics

### 1. Tool Name Accuracy

**Definition:** Percentage of turns where the router selected the correct tool name.

**Calculation:**
```
tool_accuracy = correct_tool_names / total_turns
```

**Interpretation:**
- 1.0 = Perfect tool selection
- < 0.8 = Significant routing errors

### 2. Argument Accuracy

**Definition:** Percentage of turns where all required arguments were correctly extracted.

**Calculation:**
```
arg_accuracy = correct_arguments / total_turns
```

**Matching Rules:**
- All expected arguments must be present
- Values must match exactly
- Extra arguments are allowed

### 3. Overall Accuracy

**Definition:** Percentage of turns where both tool name AND arguments are correct.

**Calculation:**
```
overall_accuracy = (tool_correct AND args_correct) / total_turns
```

**This is the primary metric.**

### 4. Max Turn at Threshold

**Definition:** Maximum turn number where cumulative accuracy ≥ 80%.

**Calculation:**
```
For each turn i:
    cumulative_accuracy_i = correct_turns[1:i] / i
    if cumulative_accuracy_i >= 0.8:
        max_turn = i
```

**Interpretation:**
- Higher = Better sustained accuracy
- 0 = Never reached 80%
- Equal to total turns = Maintained throughout

### 5. Confidence Calibration

**Definition:** How well confidence scores align with correctness.

**Metrics:**
- Average confidence on correct decisions
- Average confidence on incorrect decisions
- Confidence-accuracy correlation

**Well-calibrated:**
- High confidence → High accuracy
- Low confidence → Low accuracy

## Per-Mode Comparison

### Expected Patterns

**Prompt-only:**
- Baseline performance
- May struggle with tool selection
- Confidence may be poorly calibrated

**Policy-only:**
- Better than prompt-only
- Improved tool selection
- Still may miss context

**RAG:**
- Significant improvement
- Better tool selection
- Context-aware decisions

**RAG + Few-shot:**
- Best performance
- Highest accuracy
- Best confidence calibration

## Degradation Analysis

### Accuracy Degradation

**Definition:** How accuracy changes across turns.

**Patterns:**
- **Stable:** Accuracy remains constant
- **Degrading:** Accuracy decreases over turns
- **Improving:** Accuracy increases (learning effect)

**Causes of Degradation:**
- Context window limitations
- Accumulated errors
- Conversation drift
- Tool dependency chains

### Turn-by-Turn Analysis

Plot cumulative accuracy at each turn:

```
Turn 1: 100%
Turn 2: 100%
Turn 3: 100%
Turn 4: 75%   ← Degradation starts
Turn 5: 60%
Turn 6: 50%
Turn 7: 43%
```

**Max turn at 80%: 3**

## Statistical Significance

### Comparing Modes

Use paired t-test or Wilcoxon signed-rank test:

```python
from scipy import stats

# Compare two modes
mode_a_accuracies = [0.85, 0.90, 0.88]
mode_b_accuracies = [0.75, 0.78, 0.80]

statistic, p_value = stats.wilcoxon(mode_a_accuracies, mode_b_accuracies)
```

**Interpretation:**
- p < 0.05: Significant difference
- p ≥ 0.05: No significant difference

## Visualization

### 1. Turn Accuracy Curves

Line plot showing cumulative accuracy per turn for each mode.

**X-axis:** Turn number
**Y-axis:** Cumulative accuracy
**Lines:** One per mode
**Reference:** 80% threshold line

### 2. Overall Accuracy Bar Chart

Bar chart comparing overall accuracy across modes.

**X-axis:** Mode
**Y-axis:** Overall accuracy
**Bars:** Grouped by scenario

### 3. Max Turns Bar Chart

Bar chart showing max turns at 80% threshold.

**X-axis:** Mode
**Y-axis:** Number of turns
**Bars:** Grouped by scenario

### 4. Confidence Distribution

Box plot or violin plot of confidence scores.

**X-axis:** Mode
**Y-axis:** Confidence score
**Split by:** Correct vs Incorrect

## Reporting

### Summary Table

| Scenario | Mode | Accuracy | Correct | Total | Max Turn | Avg Confidence |
|----------|------|----------|---------|-------|----------|----------------|
| Insurance | prompt_only | 71.4% | 5 | 7 | 3 | 0.82 |
| Insurance | rag_fewshot | 100% | 7 | 7 | 7 | 0.94 |

### Key Findings

1. **Best Mode:** RAG + Few-shot (95% accuracy)
2. **Biggest Improvement:** Prompt-only → RAG (+20%)
3. **Most Reliable:** RAG + Few-shot (7/7 turns at 80%)
4. **Confidence:** Well-calibrated in RAG modes

### Recommendations

Based on metrics:
- Use RAG + Few-shot for production
- Minimum 5 examples per tool
- Monitor confidence scores
- Alert on confidence < 0.7
