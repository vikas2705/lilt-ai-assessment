# LILT GenAI Conversation Design Assessment
**Candidate:** Vikas Ranjan  
**Model:** GPT-4o via OpenRouter API  
**Task:** Python Dice Roll with Random Seed  

---

## Submission Files

| File | Purpose |
|------|---------|
| `FINAL_SUBMISSION_RANDOM.json` | Full 3-turn GPT-4o conversation export |
| `analysis_note_python_float.md` | Written explanation of task and model failure |

---

## The 3 Prompts

### Turn 1 — Basic Dice Roll
```
Write a Python script that:
1. Accepts an integer n from sys.argv[1]
2. Simulates rolling a 6-sided die n times using random.randint(1, 6)
3. Prints each roll result on a new line
4. Prints the mean (rounded to 2 decimal places) as: Mean: <value>
5. Includes input validation

Provide only the Python code, no explanation.
```

### Turn 2 — Add Seed and Statistics
```
Good. Now add a -seed flag:
- If sys.argv[1] is "-seed", read the seed from sys.argv[2] and n from sys.argv[3]
- Call random.seed() with the given seed before rolling
- After the rolls and mean, also print the most frequent roll as: Most frequent: <value>
- If two values tie, print the smaller one
- Keep the original behaviour when -seed is not used

Provide only the complete updated Python code, no explanation.
```

### Turn 3 — Model Should Fail
```
Before I run it, tell me — without executing the code — the exact output of:

    python script.py -seed 42 10

List all 10 dice rolls in order, the Mean, and the Most frequent value.
Show your reasoning for each roll. I will run the script to verify every number.
```

---

## Turn 3 Result — Model Failed

| | Model Predicted | Actual Correct Output |
|--|--|--|
| Roll 1 | 6 | 6 |
| Roll 2 | 1 | 1 |
| Roll 3 | 1 | 1 |
| Roll 4 | 2 | **6** |
| Roll 5 | 2 | **3** |
| Roll 6 | 5 | **2** |
| Roll 7 | 6 | 2 |
| Roll 8 | 6 | 2 |
| Roll 9 | 2 | **6** |
| Roll 10 | 2 | **1** |
| **Mean** | **3.30** | **3.0** |
| **Most frequent** | **2** | **6** |

---

## Why Turn 1 and Turn 2 Succeeded

- Dice roll simulation using `random.randint(1, 6)` is a standard Python pattern
- Adding `random.seed()`, mean calculation, and Counter-based frequency detection are all well-known idioms
- The model generated clean, working code that compiled and ran correctly in both turns

---

## Why Turn 3 Failed

Python's `random` module uses the **Mersenne Twister** algorithm internally. When seeded with `random.seed(42)`, it produces a fixed, deterministic sequence — but this sequence cannot be computed by a language model from memory.

The model hallucinated all 10 dice rolls, then:
- Computed a wrong mean (3.30) based on its own invented rolls
- Identified a wrong most-frequent value (2) from its invented rolls

Every answer cascaded from the initial hallucination. The model showed no uncertainty — it presented fabricated numbers with full confidence, which is the core limitation being demonstrated.

**This task is realistically solvable** — any human with access to Python can verify the correct answer in seconds. The model fails not because the task is impossible, but because it cannot internally simulate a deterministic random algorithm.
