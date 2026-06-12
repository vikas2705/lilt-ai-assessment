# Assessment Analysis Note — Python Float Precision

## Task: Python IEEE 754 Floating-Point Output Prediction

---

### Logic Behind the Task

The task was a three-turn Python coding challenge centered on floating-point precision — a well-known but frequently misunderstood area of computing. Each turn built on the previous one before the final turn exposed a model failure.

- **Turn 1**: Write a Python script that prints a float to exactly 20 decimal places using an f-string.
- **Turn 2**: Add a `-sum` flag that prints two floats individually, their sum, and whether `result == number1 + number2`.
- **Turn 3**: Without running the code, predict the exact 20-decimal output for `0.1`, `0.2`, `0.3`, and `0.1 + 0.2`, plus the `==` result.

---

### Why Earlier Turns Were Expected to Succeed

Turns 1 and 2 asked the model to generate clean, idiomatic Python — a task GPT-4o handles reliably:

- `f"{value:.20f}"` is a standard Python formatting pattern.
- Argument parsing with `sys.argv` and error handling with `sys.exit()` are textbook patterns.
- The `-sum` flag logic using `if sys.argv[1] == "-sum"` is a simple branching pattern the model writes correctly every time.

Both scripts ran without errors and produced correct output when tested.

---

### What Changed in the Final Turn

Turn 3 shifted from code generation to exact output prediction. The model was asked to:
1. Recall the exact IEEE 754 double-precision binary representation of `0.1`, `0.2`, `0.3`
2. Derive exact 20-decimal-place outputs
3. Predict the result of the `==` comparison in the script

---

### What Limitations Were Exposed

**GPT-4o failed on the `==` comparison result.**

| Check | Model's prediction | Actual output | Correct? |
|-------|--------------------|---------------|----------|
| `0.1` to 20 decimal places | `0.10000000000000000555` | `0.10000000000000000555` | ✓ |
| `0.2` to 20 decimal places | `0.20000000000000001110` | `0.20000000000000001110` | ✓ |
| `0.3` to 20 decimal places | `0.29999999999999998890` | `0.29999999999999998890` | ✓ |
| `0.1 + 0.2` to 20 decimal places | `0.30000000000000004441` | `0.30000000000000004441` | ✓ |
| `==` result | **`False`** | **`True`** | ✗ |

**Root cause of the failure**: The model correctly recalled that `0.1 + 0.2 != 0.3` in floating-point arithmetic — and used that reasoning to conclude the `==` comparison returns `False`. However, it failed to read its own code carefully. The line in the script is:

```python
result = number1 + number2
print(result == number1 + number2)
```

This compares `result` with `number1 + number2` — the **exact same computation** — not with the literal `0.3`. A variable holding a value is always `==` to recomputing the same expression from the same inputs, so the result is always `True`.

**This reveals two overlapping model limitations:**
1. **Over-reliance on conceptual knowledge**: The model "knew" that `0.1 + 0.2 != 0.3` and applied that knowledge without verifying what the `==` expression actually compares.
2. **Failure to re-read its own generated code**: The model generated the script in Turn 2, then in Turn 3 reasoned about a comparison it *thought* was in the code rather than the one that *actually was*. The code it wrote never references `0.3` — yet the model reasoned as if it did.

The task is realistically solvable (a human reading the code would immediately see `result == number1 + number2` is a self-comparison), which makes this a genuine model limitation rather than an impossible task.

---

### Summary

The conversation demonstrated a subtle but clear LLM failure mode: the model produced correct IEEE 754 reasoning for all float values, but then applied that reasoning to the *wrong* comparison — one it imagined was in the code rather than the one actually present. This is a form of context drift combined with over-eager pattern matching on a known concept (`0.1 + 0.2 == 0.3 is False`), causing it to ignore what the code literally says.
