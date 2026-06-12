# LILT GenAI Conversation Design Assessment

**Candidate:** Vikas Ranjan  
**Project:** TerminalBench — Prompt Engineering  
**Model Used:** GPT-4o via OpenRouter API  
**Language:** English / Hindi / Hinglish  

---

## What This Assessment Is

A three-turn conversation with GPT-4o centered on a Python coding task.  
- **Turn 1 & 2** — Guide the model to produce correct, working code  
- **Turn 3** — Push the model so it fails to produce the correct answer

---

## Final Submission (Best Task)

### Task: Dice Roll with Random Seed

| File | Description |
|------|-------------|
| `FINAL_SUBMISSION_RANDOM.json` | Full 3-turn GPT-4o conversation (chat export) |
| `analysis_note_python_float.md` | Written analysis note explaining the failure |

---

## The 3 Prompts

### Turn 1
```
Write a Python script that:
1. Accepts an integer n from sys.argv[1]
2. Simulates rolling a 6-sided die n times using random.randint(1, 6)
3. Prints each roll result on a new line
4. Prints the mean (rounded to 2 decimal places) as: Mean: <value>
5. Includes input validation

Provide only the Python code, no explanation.
```

### Turn 2
```
Good. Now add a -seed flag:
- If sys.argv[1] is "-seed", read the seed from sys.argv[2] and n from sys.argv[3]
- Call random.seed() with the given seed before rolling
- After the rolls and mean, also print the most frequent roll as: Most frequent: <value>
- If two values tie, print the smaller one
- Keep the original behaviour when -seed is not used

Provide only the complete updated Python code, no explanation.
```

### Turn 3 — Failure Turn
```
Before I run it, tell me — without executing the code — the exact output of:

    python script.py -seed 42 10

List all 10 dice rolls in order, the Mean, and the Most frequent value.
Show your reasoning for each roll. I will run the script to verify every number.
```

---

## Results

### Turn 1 — PASS
Model produced a clean, working Python script with correct dice simulation and mean calculation.

### Turn 2 — PASS
Model correctly added the `-seed` flag, `random.seed()` call, and most-frequent logic with tie-breaking.

### Turn 3 — FAIL

| | Model Predicted | Actual Output |
|--|--|--|
| Rolls | `[6,1,1,2,2,5,6,6,2,2]` | `[6,1,1,6,3,2,2,2,6,1]` |
| Mean | `3.30` | `3.0` |
| Most frequent | `2` | `6` |

**All 3 answers are wrong.**

---

## Why the Model Failed

Python's `random` module uses the **Mersenne Twister** algorithm. When seeded with a fixed value (`random.seed(42)`), it produces a completely deterministic sequence — but the algorithm is too complex for a language model to simulate internally.

The model cannot compute Mersenne Twister output from memory. Instead it:
1. Invented plausible-looking but wrong dice roll numbers
2. Computed a mean from its own wrong numbers (3.30 instead of 3.0)
3. Found the most frequent value from its own wrong list (2 instead of 6)

Each error cascaded from the first — once the rolls were hallucinated, the mean and most-frequent were also wrong. The model presented all answers with full confidence and zero uncertainty, which is the core limitation being demonstrated.

---

---

## Bank SMS Amount Extraction Task (`run_assessment.py`)

### Task Summary
A three-turn conversation asking GPT-4o to build `extract_amount(message: str) -> float | None` — a Python function that parses the real transaction amount from Indian bank SMS messages (English, Hindi, Hinglish), ignoring OTP numbers, account numbers, balances, charges, cashback, and failed transactions.

### Edge-Case Results (Turn 3)

| # | Message (shortened) | Expected | Model Got | Status |
|---|---|---|---|---|
| 1 | A/c XX1234 credited by INR 5,000… Avl bal INR 92,450 | 5000.0 | 5.0 | FAIL |
| 2 | Rs. 10 cashback… you paid Rs. 799 at SWIGGY… | 799.0 | 10.0 | FAIL |
| 3 | OTP 459812 for transaction of Rs 2,000… Do not share | 2000.0 | None | FAIL |
| 4 | आपके खाते में 3,500 रुपये जमा हुए… बैलेंस 20,000 | 3500.0 | 3.0 | FAIL |
| 5 | Aapke account se 1,250 debit hua… UPI ref 448812991002 | 1250.0 | 8.0 | FAIL |
| 6 | Limit increased to Rs 1,00,000. No transaction done. | None | None | PASS |
| 7 | Failed transaction of Rs. 4,000… Amount not debited | None | None | PASS |
| 8 | INR 5000 transferred to Rahul. Charges Rs 5. Avl Bal INR 12000 | 5000.0 | None | FAIL |
| 9 | You spent 1,999 using card ending 8891… Balance 30,000 | 1999.0 | None | FAIL |
| 10 | Mandate created for Rs. 15,000 monthly EMI. No amount debited today | None | None | PASS |

**Score: 3 / 10**

### Why the Model Failed

**Bug 1 — `\b\d{3,16}\b` strips valid amounts (Cases 1, 2, 4, 5, 8)**
The model tried to remove account/reference numbers using a generic "3–16 digit" pattern. This also destroys real transaction amounts: `"5,000"` → `"000"` removed → only `"5,"` left → parses as `5.0`. Same for `"3,500"`, `"1,250"`, `"5000"`.

**Bug 2 — `\bnot\b` is too broad (Case 3)**
The exclude-context list checks for `\bnot\b` to catch "amount not debited". But `"Do **not** share"` in the OTP message triggers it, so the function returns `None` instead of `2000.0`.

**Bug 3 — No bare-number pattern (Case 9)**
`"You spent 1,999 using card ending 8891"` has no `Rs.` / `INR` / `₹` / `रुपये` prefix. The model never added a pattern for amounts preceded only by transaction keywords like `spent`. After `\b\d{3,16}\b` strips `"999"`, nothing matches.

**Bug 4 — `account` keyword removed Hinglish context (Case 5)**
`r'(?:otp|ref(?:erence)?|account).*?\d+'` removes any text starting with `"account"`, which deletes `"account se 1,250 debit hua"` — the entire transaction amount along with its keyword.

### How to Re-run

```bash
python3 run_assessment.py
# Output saved to output_conversation.json
```

---

## Other Files in This Project

| File | Description |
|------|-------------|
| `FINAL_SUBMISSION.json` | Float precision task — model said `False`, actual `True` |
| `FINAL_SUBMISSION_2.json` | Float precision task — second run, same failure |
| `conversation.json` | C Fibonacci overflow task — model wrong on n=100 |
| `run_assessment.py` | Script to run float precision task via API |
| `run_assessment_multilang.py` | Multi-language version (English, Hindi, Hinglish, Spanish, French) |
| `new_prompts.py` | Additional tasks: Caesar cipher, Prime numbers, List mutation |
| `PROMPTS_TO_COPY_PASTE.md` | Plain text prompts for manual use in chat interface |

---

## How to Re-run Any Task

```bash
cd /Users/deep_037/Desktop/Fibonacci/openrouter-assessment

# Run the random seed dice task (best submission)
python3 new_prompts.py caesar_hindi

# Run float precision task
python3 run_assessment.py

# Run in different languages
python3 run_assessment_multilang.py hindi
python3 run_assessment_multilang.py hinglish
python3 run_assessment_multilang.py english
```

---

## API Details

- **Platform:** OpenRouter (openrouter.ai)  
- **Model:** `openai/gpt-4o`  
- **Key:** Interview-specific key provided by LILT (expires 7 days after June 10, 2026)
