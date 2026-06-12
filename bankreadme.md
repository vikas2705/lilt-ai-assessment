# Bank SMS Amount Extraction Task

**Model:** GPT-4o via OpenRouter  
**Script:** `run_assessment.py`  
**Output:** `output_conversation.json`

---

## Task Summary

A three-turn conversation asking GPT-4o to build:

```python
extract_amount(message: str) -> float | None
```

The function should parse the real transaction amount from Indian bank SMS messages (English, Hindi, Hinglish), ignoring OTP numbers, account numbers, balances, charges, cashback, and failed transactions.

---

## The 3 Prompts

### Turn 1 — Basic Parser
Ask the model to write `extract_amount()` supporting formats like `Rs. 1200`, `INR 5,000`, `₹2,499.50`, `5000 रुपये`, and Hinglish like `Aapke account se 1,250 debit hua`.

### Turn 2 — Improve It
Ask the model to ignore OTPs, account/card/UPI reference numbers, available balance, and support debit/credit keywords in English, Hindi, and Hinglish.

### Turn 3 — Stress Test (designed to break the model)
Give 10 difficult edge cases covering cashback, OTP messages, Hindi-only text, mandate amounts, failed transactions, charges, and bare numbers without currency prefix.

---

## Edge-Case Results (Turn 3)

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

**Final Score: 3 / 10**

---

## Why the Model Failed

### Bug 1 — `\b\d{3,16}\b` destroys valid amounts (Cases 1, 2, 4, 5, 8)
The model used a broad regex to remove account/reference numbers (any 3–16 digit sequence). This also strips real transaction amounts:

- `"INR 5,000"` → `"000"` removed → `"INR 5,"` → parses as `5.0` (expected `5000.0`)
- `"3,500 रुपये"` → `"500"` removed → `"3,"` → parses as `3.0` (expected `3500.0`)
- `"INR 5000"` → entire `"5000"` removed → no match → returns `None`

**Fix needed:** Only remove numbers in specific identifier contexts (after `Ref`, `UPI`, `A/c`, card endings), not all long numbers.

---

### Bug 2 — `\bnot\b` is too broad (Case 3)
The model added `r'\bnot\b'` to the failure-detection list to catch phrases like "amount **not** debited". But the OTP message contains `"Do **not** share"` which also triggers it — function returns `None` instead of `2000.0`.

**Fix needed:** Use tighter patterns like `r'not\s+debited'` or `r'amount\s+not'` instead of bare `\bnot\b`.

---

### Bug 3 — No bare-number pattern (Case 9)
`"You spent 1,999 using card ending 8891"` has no `Rs.` / `INR` / `₹` / `रुपये` currency prefix. The model never added a pattern for amounts that appear directly after transaction keywords like `spent`. After `\b\d{3,16}\b` strips `"999"`, nothing matches → returns `None`.

**Fix needed:** Add a pattern like `r'(?:spent|paid)\s+([0-9,]+(?:\.[0-9]+)?)'`.

---

### Bug 4 — `account` keyword removes Hinglish transaction context (Case 5)
The pattern `r'(?:otp|ref(?:erence)?|account).*?\d+'` is meant to strip account numbers but it matches `"account se 1,250 debit hua"` — deleting the entire transaction amount along with its Hinglish keyword.

**Fix needed:** Only strip `account` when followed by an identifier pattern like `r'account\s+(?:no\.?|number|#)?\s*[A-ZX0-9]+'`, not any sentence containing the word "account".

---

## How to Re-run

```bash
cd /path/to/openrouter-assessment
python3 run_assessment.py
# Full conversation saved to output_conversation.json
```
