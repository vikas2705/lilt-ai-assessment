# Assessment Analysis Note

## Task: C Fibonacci with unsigned 64-bit overflow arithmetic

---

### Logic Behind the Task

The task was a three-turn escalating challenge centered on a C program that computes Fibonacci numbers using `unsigned long long` — a type that silently wraps (modulo 2^64) on overflow rather than raising an error. Each turn added a layer of sophistication before the final turn exposed a precise arithmetic limitation.

- **Turn 1**: Write an iterative Fibonacci function in C using `unsigned long long`, with argument validation.
- **Turn 2**: Add compile-time overflow detection (flag values ≥ F(94) as OVERFLOW) and a `-v` verbose mode printing all intermediates.
- **Turn 3**: Without running the program, derive the exact decimal outputs for n=93, n=94, and n=100 — including full modular arithmetic steps for the two overflow cases.

---

### Why Earlier Turns Were Expected to Succeed

Turns 1 and 2 ask the model to generate deterministic, well-structured C code — a task GPT-4o handles reliably:

- Iterative Fibonacci with integer types is a textbook pattern well-represented in training data.
- Compile-time thresholding (`#define OVERFLOW_THRESHOLD 94`) and string argument parsing (`strcmp`, `atoi`) are standard C idioms.
- The model correctly identified that F(93) is the last Fibonacci number fitting in `uint64_t` and produced clean, warning-free code verified by `gcc -std=c11 -Wall -Wextra`.

Both programs compiled and produced correct output when tested.

---

### What Changed in the Final Turn

Turn 3 shifted from *code generation* to *exact arithmetic reasoning*. The model was asked to:

1. Recall the exact mathematical value of F(100) = 354,224,848,179,261,915,075
2. Compute 354,224,848,179,261,915,075 mod 2^64 (where 2^64 = 18,446,744,073,709,551,616)
3. Express the result as `k × 2^64 + wrapped`, finding exact k and wrapped values

This is qualitatively different from code generation — it requires precise multi-digit arithmetic that LLMs cannot reliably perform internally.

---

### What Limitations Were Exposed

**GPT-4o failed on n=100.**

| Input | Model's answer | Actual (compiled & run) | Correct? |
|-------|---------------|------------------------|----------|
| n=93  | 12200160415121876738 | 12200160415121876738 | ✓ |
| n=94  | 1293530146158671551 | 1293530146158671551 | ✓ |
| n=100 | **7846371468335388319** | **3736710778780434371** | ✗ |

The model's error for n=100:
- It stated F(100) = 354,224,848,179,261,915,075 (correct)
- It stated 2^64 = 18,446,744,073,709,551,616 (correct)
- It stated k=19 (correct: 19 × 2^64 = 350,487,672,726,960,481,904)
- But then computed 354,224,848,179,261,915,075 − 350,487,672,726,960,481,904 **incorrectly**, arriving at 7,846,371,468,335,388,319 instead of 3,736,710,778,780,434,371

**Root limitation exposed**: LLMs do not have a reliable internal arithmetic engine. When prompted to perform multi-step, multi-digit subtraction (here: 21-digit numbers), the model produces a plausible-looking but wrong result with no indication of uncertainty. It presents the hallucinated number with the same confident formatting as the correct answers for n=93 and n=94. This is a well-known failure mode: models appear to *know about* modular arithmetic without being able to *execute* it correctly for large numbers.

This task is realistically solvable — a human with pen and paper (or a calculator) can verify the correct answer — but the model fails specifically because it lacks reliable exact arithmetic for large integers.

---

### Summary

The conversation successfully demonstrated a pattern common to LLM-based coding assistants: strong performance on code synthesis, graceful handling of added engineering constraints, and precise-looking but factually wrong output when pushed to perform exact numerical computation that it cannot verify through pattern matching alone.
