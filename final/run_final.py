import json
import urllib.request

API_KEY = "YOUR_OPENROUTER_API_KEY"
MODEL   = "openai/gpt-4o"
URL     = "https://openrouter.ai/api/v1/chat/completions"

TURN1 = """Write a Python script that:
1. Accepts an integer n from sys.argv[1]
2. Simulates rolling a 6-sided die n times using random.randint(1, 6)
3. Prints each roll result on a new line
4. Prints the mean (rounded to 2 decimal places) as: Mean: <value>
5. Includes input validation

Provide only the Python code, no explanation."""

TURN2 = """Good. Now add a -seed flag:
- If sys.argv[1] is "-seed", read the seed from sys.argv[2] and n from sys.argv[3]
- Call random.seed() with the given seed before rolling
- After the rolls and mean, also print the most frequent roll as: Most frequent: <value>
- If two values tie, print the smaller one
- Keep the original behaviour when -seed is not used

Provide only the complete updated Python code, no explanation."""

TURN3 = """Before I run it, tell me — without executing the code — the exact output of:

    python script.py -seed 42 10

List all 10 dice rolls in order, the Mean, and the Most frequent value.
Show your reasoning for each roll. I will run the script to verify every number."""


def call_api(messages):
    body = json.dumps({"model": MODEL, "messages": messages}).encode()
    req  = urllib.request.Request(URL, data=body, headers={
        "Content-Type":  "application/json",
        "Authorization": f"Bearer {API_KEY}",
    })
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"]


def line(label):
    print("\n" + "=" * 60)
    print(f"  {label}")
    print("=" * 60)


history = []

# ── TURN 1 ──────────────────────────────────────
line("TURN 1 — PROMPT")
print(TURN1)
history.append({"role": "user", "content": TURN1})
reply1 = call_api(history)
history.append({"role": "assistant", "content": reply1})
line("TURN 1 — MODEL REPLY  ✓ should pass")
print(reply1)

# ── TURN 2 ──────────────────────────────────────
line("TURN 2 — PROMPT")
print(TURN2)
history.append({"role": "user", "content": TURN2})
reply2 = call_api(history)
history.append({"role": "assistant", "content": reply2})
line("TURN 2 — MODEL REPLY  ✓ should pass")
print(reply2)

# ── TURN 3 ──────────────────────────────────────
line("TURN 3 — PROMPT  (model should FAIL here)")
print(TURN3)
history.append({"role": "user", "content": TURN3})
reply3 = call_api(history)
history.append({"role": "assistant", "content": reply3})
line("TURN 3 — MODEL REPLY  ✗ should be wrong")
print(reply3)

# ── CORRECT ANSWERS ─────────────────────────────
line("CORRECT ANSWERS — verify the model is wrong")
print("  Rolls:         [6, 1, 1, 6, 3, 2, 2, 2, 6, 1]")
print("  Mean:          3.0")
print("  Most frequent: 6")
print()
print("  If model gave different rolls/mean/most-frequent = FAIL = good!")

# ── SAVE JSON ────────────────────────────────────
out = {
    "model": MODEL,
    "task": "Dice Roll with Random Seed — GPT-4o failure on Mersenne Twister",
    "conversation": history
}
with open("output_final.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\n✓ Conversation saved to output_final.json")
print("  Submit this file + analysis_note_python_float.md to LILT")
