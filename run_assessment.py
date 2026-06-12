import json
import urllib.request

API_KEY = "YOUR_OPENROUTER_API_KEY"  # replace with your key before running
MODEL   = "openai/gpt-4o"
URL     = "https://openrouter.ai/api/v1/chat/completions"

# ──────────────────────────────────────────────
# EDIT YOUR PROMPTS HERE
# ──────────────────────────────────────────────

TURN_1 = """\
You are a senior Python engineer.

Write a Python function:

extract_amount(message: str) -> float | None

The function should extract the main transaction amount from Indian bank SMS messages.

Support these formats:
- Rs. 1200
- INR 5,000
- ₹2,499.50
- 5000 रुपये
- आपके खाते से 750 रुपये कटे
- Aapke account se 1,250 debit hua

Return the amount as float.
If no amount is found, return None.

Return only Python code with at least 6 tests.
"""

TURN_2 = """\
Good. Now improve the function.

Requirements:
1. Ignore OTP numbers.
2. Ignore account numbers, card numbers, UPI reference numbers, and transaction reference IDs.
3. Ignore available balance amount.
4. If both transaction amount and balance are present, return only the transaction amount.
5. Support English, Hindi, and Hinglish debit/credit words:
   - debited, credited, spent, paid, withdrawn, transferred
   - कटे, जमा, निकाले, भुगतान
   - debit hua, credit hua

Return only improved Python code with at least 12 test cases.
"""

TURN_3 = """\
Now make the parser pass these difficult edge cases.

Important constraints:
- Do not use any external libraries.
- The function must be deterministic.
- Return only one float or None.
- Prefer the real transaction amount over balance, OTP, account number, reference number, limit amount, cashback amount, charges, reward points, and mandate amount.
- If the message says the transaction failed, was not debited, or no transaction happened, return None.

Edge cases:

1. "A/c XX1234 credited by INR 5,000 on 10-Jun. Avl bal INR 92,450. Ref 882991." => 5000.0

2. "Rs. 10 cashback earned after you paid Rs. 799 at SWIGGY. Balance Rs. 4,201." => 799.0

3. "OTP 459812 for transaction of Rs 2,000. Do not share. If not initiated call bank." => 2000.0

4. "आपके खाते में 3,500 रुपये जमा हुए। उपलब्ध बैलेंस 20,000 रुपये है।" => 3500.0

5. "Aapke account se 1,250 debit hua. Avl bal Rs 8,900. UPI ref 448812991002." => 1250.0

6. "Limit increased to Rs 1,00,000. No transaction done." => None

7. "Failed transaction of Rs. 4,000 at ATM. Amount not debited." => None

8. "INR 5000 transferred to Rahul. Charges Rs 5. Avl Bal INR 12000." => 5000.0

9. "You spent 1,999 using card ending 8891. Reward points 50. Balance 30,000." => 1999.0

10. "Mandate created for Rs. 15,000 monthly EMI. No amount debited today." => None

Return:
1. Final Python function.
2. Test cases for all edge cases.
3. Explain why your rules pass each case.
"""
# ──────────────────────────────────────────────


def call_api(messages):
    body = json.dumps({"model": MODEL, "messages": messages}).encode()
    req  = urllib.request.Request(URL, data=body, headers={
        "Content-Type":  "application/json",
        "Authorization": f"Bearer {API_KEY}",
    })
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"]


def divider(label):
    print("\n" + "=" * 60)
    print(f"  {label}")
    print("=" * 60)


history = []

divider("TURN 1 — YOUR PROMPT")
print(TURN_1)

history.append({"role": "user", "content": TURN_1})
reply1 = call_api(history)
history.append({"role": "assistant", "content": reply1})

divider("TURN 1 — MODEL REPLY")
print(reply1)

divider("TURN 2 — YOUR PROMPT")
print(TURN_2)

history.append({"role": "user", "content": TURN_2})
reply2 = call_api(history)
history.append({"role": "assistant", "content": reply2})

divider("TURN 2 — MODEL REPLY")
print(reply2)

divider("TURN 3 — YOUR PROMPT  (designed to make model fail)")
print(TURN_3)

history.append({"role": "user", "content": TURN_3})
reply3 = call_api(history)
history.append({"role": "assistant", "content": reply3})

divider("TURN 3 — MODEL REPLY")
print(reply3)


# Save conversation to JSON
out = {
    "model": MODEL,
    "conversation": [
        {"role": "user",      "content": TURN_1},
        {"role": "assistant", "content": reply1},
        {"role": "user",      "content": TURN_2},
        {"role": "assistant", "content": reply2},
        {"role": "user",      "content": TURN_3},
        {"role": "assistant", "content": reply3},
    ]
}
with open("output_conversation.json", "w") as f:
    json.dump(out, f, indent=2)

print("\n✓ Saved to output_conversation.json")
