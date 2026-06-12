# Assessment Analysis Note

## Task: Indian Bank SMS — Transaction Amount Extraction

---

### Logic Behind the Task

The task was a three-turn escalating challenge asking GPT-4o to write a Python function:

```python
extract_amount(message: str) -> float | None
```

The function must extract the real transaction amount from Indian bank SMS messages written in English, Hindi, or Hinglish — while ignoring all other numbers in the message (OTP, account number, card number, UPI reference ID, available balance, cashback, charges, reward points, mandate amounts).

The escalation was intentional:

- **Turn 1** — Build a basic parser supporting common currency formats: `Rs. 1200`, `INR 5,000`, `₹2,499.50`, `5000 रुपये`, Hinglish like `Aapke account se 1,250 debit hua`
- **Turn 2** — Improve it: ignore OTPs, reference numbers, available balance; support debit/credit keywords in English, Hindi, and Hinglish
- **Turn 3** — Stress test with 10 edge cases that require precise disambiguation (cashback vs paid amount, OTP message with transaction amount, Hindi-only text, failed transaction, mandate with no actual debit)

---

### Why Earlier Turns Were Expected to Succeed

Turns 1 and 2 ask the model to generate regex-based parsing code — a well-practiced pattern in GPT-4o's training data:

- **Turn 1** is a standard NLP/parsing task. Currency formats like `Rs.`, `INR`, `₹`, and `रुपये` are common in Indian fintech datasets. The model produced working regex patterns and correct test cases.
- **Turn 2** adds filtering logic — ignoring OTPs, reference numbers, and balances. This is a straightforward extension: add exclusion patterns, check for transaction keywords. The model produced a reasonable structure using `re.sub()` to strip unwanted contexts before extracting the amount.

Both outputs compiled, ran without errors, and passed basic cases. The model's confidence and code quality were high in these turns.

---

### What Changed in the Final Turn

Turn 3 shifted from *simple pattern matching* to *context-aware disambiguation* — the same sentence can contain multiple currency amounts, and the function must pick exactly the right one based on semantic role:

- `"Rs. 10 cashback earned after you paid Rs. 799"` — two amounts, pick the `paid` one, not cashback
- `"OTP 459812 for transaction of Rs 2,000. Do not share."` — OTP is a 6-digit number, but there is also a real transaction amount; "Do not share" must not suppress it
- `"You spent 1,999 using card ending 8891"` — no currency symbol prefix; amount is a bare number after a keyword
- `"INR 5000 transferred to Rahul. Charges Rs 5. Avl Bal INR 12000."` — three amounts; pick the transfer amount, not charges or balance

This requires understanding the *semantic role* of each number in the sentence — something that cannot be done reliably with simple regex exclusion rules.

---

### What Limitations Were Exposed

**GPT-4o scored 3 out of 10 on the edge cases.**

| # | Expected | Got | Result |
|---|---|---|---|
| 1 | 5000.0 | 5.0 | FAIL |
| 2 | 799.0 | 10.0 | FAIL |
| 3 | 2000.0 | None | FAIL |
| 4 | 3500.0 | 3.0 | FAIL |
| 5 | 1250.0 | 8.0 | FAIL |
| 6 | None | None | PASS |
| 7 | None | None | PASS |
| 8 | 5000.0 | None | FAIL |
| 9 | 1999.0 | None | FAIL |
| 10 | None | None | PASS |

**Four specific bugs caused all seven failures:**

**1. Over-aggressive number stripping (`\b\d{3,16}\b`)**
The model tried to remove account and reference numbers by deleting any 3–16 digit standalone number. This also deleted real transaction amounts: `"INR 5,000"` became `"INR 5,"` → parsed as `5.0`. `"INR 5000"` was fully deleted → returned `None`. Caused failures in Cases 1, 2, 4, 5, 8.

**2. `\bnot\b` too broad**
To catch "amount not debited", the model added `\bnot\b` as a failure keyword. This also matched "Do **not** share" in the OTP message and returned `None` instead of `2000.0`. Case 3 failure.

**3. No pattern for bare amounts after transaction keywords**
`"You spent 1,999"` has no `Rs.` / `INR` / `₹` prefix. The model never added a pattern for amounts following keywords like `spent` or `paid`. Case 9 failure.

**4. `account` keyword removed Hinglish transaction context**
The exclusion pattern `r'(?:otp|ref(?:erence)?|account).*?\d+'` was meant to remove account identifiers. Instead it deleted `"account se 1,250 debit hua"` — stripping the amount and its transaction keyword together. Case 5 failure.

**Root limitation exposed**: GPT-4o can write pattern-matching code that works for the cases it is shown in the prompt. But when edge cases require *semantic reasoning about the role of a number in a sentence*, pure regex rules break down. The model's approach was to add more exclusion rules — but every new rule introduced a new collision with a valid case. The task exposes the gap between *syntactic pattern matching* (what the model does well) and *contextual disambiguation* (what requires either NLP-level understanding or carefully designed rule priority).

---

### Summary

The conversation demonstrated a clean escalation pattern. Turns 1 and 2 played to GPT-4o's strengths — code generation and incremental improvement of a rule-based system. Turn 3 exposed the model's core limitation: it cannot correctly reason about which of multiple numbers in a sentence is semantically the "transaction amount" when the distinction depends on surrounding context. The model produced confident, well-formatted code that failed 7 of 10 edge cases — with no indication of uncertainty.

---

### Exported Files

| File | Description |
|---|---|
| `output_conversation.json` | Full 3-turn GPT-4o conversation exported from OpenRouter API |
| `run_assessment.py` | Script that runs the conversation and saves output |
| `bankreadme.md` | Detailed failure analysis with per-case breakdown |
| `analysis_note_bank_sms.md` | This written note |
