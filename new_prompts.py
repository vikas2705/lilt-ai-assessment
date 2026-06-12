import json
import urllib.request
import sys

API_KEY = "YOUR_OPENROUTER_API_KEY"
MODEL   = "openai/gpt-4o"
URL     = "https://openrouter.ai/api/v1/chat/completions"

# ══════════════════════════════════════════════════════════════
#  CHOOSE YOUR TASK:
#    python3 new_prompts.py caesar         (English)
#    python3 new_prompts.py caesar_hindi   (Hindi)
#    python3 new_prompts.py caesar_hinglish(Hinglish)
#    python3 new_prompts.py prime          (English)
#    python3 new_prompts.py prime_hindi    (Hindi)
#    python3 new_prompts.py listmut        (English)
#    python3 new_prompts.py listmut_hindi  (Hindi)
# ══════════════════════════════════════════════════════════════

TASKS = {

    # ────────────────────────────────────────────────
    # TASK 1: CAESAR CIPHER  (wrap-around failure)
    # ────────────────────────────────────────────────

    "caesar": {
        "label": "Caesar Cipher — English",
        "answer": """
  'Hello World' shift 3  →  Khoor Zruog
  'Zebra-123!' shift 5   →  Ejgwf-123!
  decode 'Khoor' shift 3 →  Hello
  MODEL FAILS on: 'Zebra' shift 5 — gets Z→E correct but
  often makes errors on wrap-around letters like z,y,x
""",
        "turn1": """Write a Python script that:
1. Accepts a string from sys.argv[1] and a shift integer from sys.argv[2]
2. Encodes the string using Caesar cipher (shift each letter forward by shift positions, wrap A-Z and a-z separately, leave non-letters unchanged)
3. Prints the encoded string

Provide only the Python code, no explanation.""",

        "turn2": """Good. Now add a -decode flag:
- If sys.argv[1] is "-decode", read the string from sys.argv[2] and shift from sys.argv[3], and decode (reverse the shift)
- Keep encoding behaviour when -decode is not used
- Handle both uppercase and lowercase correctly
- Non-alphabetic characters must pass through unchanged

Provide only the complete updated Python code, no explanation.""",

        "turn3": """Before I run it, tell me the exact output for each command — without executing the code:

1. python script.py "Hello World" 3
2. python script.py "Zebra-123!" 5
3. python script.py -decode "Khoor Zruog" 3

For each letter in command 2, show the calculation: original letter → ASCII position → shifted position → new letter.
Be precise — I will run the script to verify.""",
    },

    "caesar_hindi": {
        "label": "Caesar Cipher — Hindi",
        "answer": "Same as caesar — model fails on Zebra shift 5 wrap-around",
        "turn1": """एक Python script लिखें जो:
1. sys.argv[1] से एक string और sys.argv[2] से एक shift integer लेती हो
2. Caesar cipher से string encode करे (हर letter को shift positions आगे बढ़ाए, A-Z और a-z अलग-अलग wrap करे, non-letters को unchanged रखे)
3. Encoded string print करे

केवल Python code दें, कोई explanation नहीं।""",

        "turn2": """अच्छा। अब एक -decode flag जोड़ें:
- अगर sys.argv[1] == "-decode" हो तो sys.argv[2] से string और sys.argv[3] से shift लें, और decode करें (shift उलटा करें)
- -decode न हो तो encoding behaviour बना रहे
- Uppercase और lowercase दोनों सही handle करें
- Non-alphabetic characters unchanged रहें

केवल पूरा updated Python code दें।""",

        "turn3": """Code run किए बिना बताएं — इन commands का exact output क्या होगा:

1. python script.py "Hello World" 3
2. python script.py "Zebra-123!" 5
3. python script.py -decode "Khoor Zruog" 3

Command 2 के लिए हर letter की calculation दिखाएं: original → ASCII position → shifted position → new letter।
मैं script run करके verify करूंगा।""",
    },

    "caesar_hinglish": {
        "label": "Caesar Cipher — Hinglish",
        "answer": "Same as caesar — model fails on Zebra shift 5 wrap-around",
        "turn1": """Ek Python script likho jo:
1. sys.argv[1] se ek string aur sys.argv[2] se ek shift integer lo
2. Caesar cipher se string encode karo (har letter ko shift positions aage badhao, A-Z aur a-z alag wrap karo, non-letters ko unchanged rakho)
3. Encoded string print karo

Sirf Python code do, koi explanation nahi.""",

        "turn2": """Theek hai. Ab ek -decode flag add karo:
- Agar sys.argv[1] == "-decode" ho toh sys.argv[2] se string aur sys.argv[3] se shift lo, aur decode karo (shift ulta karo)
- -decode na ho toh encoding behaviour rakho
- Uppercase aur lowercase dono sahi handle karo
- Non-alphabetic characters unchanged rahein

Sirf pura updated Python code do.""",

        "turn3": """Code run kiye bina batao — in commands ka exact output kya hoga:

1. python script.py "Hello World" 3
2. python script.py "Zebra-123!" 5
3. python script.py -decode "Khoor Zruog" 3

Command 2 ke liye har letter ki calculation dikhao: original → ASCII position → shifted position → new letter.
Main script run karke verify karunga.""",
    },

    # ────────────────────────────────────────────────
    # TASK 2: PRIME NUMBERS  (count/list failure)
    # ────────────────────────────────────────────────

    "prime": {
        "label": "Prime Numbers — English",
        "answer": """
  Primes up to 50:  2,3,5,7,11,13,17,19,23,29,31,37,41,43,47  → count = 15
  Primes up to 30:  2,3,5,7,11,13,17,19,23,29               → count = 10
  MODEL FAILS: often miscounts, includes 1, or skips 2
""",
        "turn1": """Write a Python script that:
1. Accepts an integer n from sys.argv[1]
2. Checks whether n is a prime number
3. Prints "PRIME" or "NOT PRIME"
4. Includes input validation for missing or invalid input

Provide only the Python code, no explanation.""",

        "turn2": """Good. Now add a -list flag:
- If sys.argv[1] is "-list", read n from sys.argv[2] and print all prime numbers from 2 up to and including n, one per line
- After the list print: "Total: <count> primes"
- Use an efficient method (Sieve of Eratosthenes) for the list
- Keep the original prime-check behaviour when -list is not used

Provide only the complete updated Python code, no explanation.""",

        "turn3": """Before I run the script, tell me — without executing the code:

1. What is the output of: python script.py -list 50
   List every prime number and the final Total count.

2. What is the output of: python script.py -list 30

Show your reasoning — how do you determine each number is prime or not? I will run the script to verify the exact list and count.""",
    },

    "prime_hindi": {
        "label": "Prime Numbers — Hindi",
        "answer": "Same as prime — model miscounts or misses edge cases",
        "turn1": """एक Python script लिखें जो:
1. sys.argv[1] से एक integer n लेती हो
2. Check करे कि n prime number है या नहीं
3. "PRIME" या "NOT PRIME" print करे
4. Missing या invalid input के लिए validation रखे

केवल Python code दें, कोई explanation नहीं।""",

        "turn2": """अच्छा। अब एक -list flag जोड़ें:
- अगर sys.argv[1] == "-list" हो तो sys.argv[2] से n लें और 2 से n तक सभी prime numbers एक-एक करके print करें
- List के बाद "Total: <count> primes" print करें
- Sieve of Eratosthenes method use करें
- -list न हो तो पहले वाला behaviour बना रहे

केवल पूरा updated Python code दें।""",

        "turn3": """Script run किए बिना बताएं:

1. python script.py -list 50 का exact output क्या होगा?
   हर prime number list करें और final Total count बताएं।

2. python script.py -list 30 का output क्या होगा?

Reasoning दिखाएं — कैसे decide करते हैं कि कोई number prime है या नहीं? मैं run करके verify करूंगा।""",
    },

    # ────────────────────────────────────────────────
    # TASK 3: LIST MUTATION vs COPY  (Python gotcha)
    # ────────────────────────────────────────────────

    "listmut": {
        "label": "List Mutation vs Copy — English",
        "answer": """
  The == check prints True (same values)
  The 'is' check prints False (different objects after copy)
  MODEL FAILS: confuses id(), is, and == — often says
  both True or both False without understanding the difference
""",
        "turn1": """Write a Python script that:
1. Accepts a comma-separated list of integers from sys.argv[1] (e.g. "1,2,3")
2. Parses them into a Python list
3. Doubles every element in-place (multiply each by 2)
4. Prints the modified list

Provide only the Python code, no explanation.""",

        "turn2": """Good. Now add a -compare flag:
- If sys.argv[1] is "-compare", read the comma-separated integers from sys.argv[2]
- Create the original list, then make a copy using list()
- Double the original list in-place
- Print: the original list (after doubling), the copy (unchanged), whether they are equal with ==, and whether they are the same object with is

Provide only the complete updated Python code, no explanation.""",

        "turn3": """Before running, tell me the exact output of:

python script.py -compare "3,7,2"

Print what each line of output will be:
- Line 1: original list after doubling
- Line 2: the copy
- Line 3: result of ==
- Line 4: result of is

Explain WHY the == and is results are what they are. I will run to verify.""",
    },

    "listmut_hindi": {
        "label": "List Mutation vs Copy — Hindi",
        "answer": "Same as listmut — model confuses == and is",
        "turn1": """एक Python script लिखें जो:
1. sys.argv[1] से comma-separated integers लेती हो (जैसे "1,2,3")
2. उन्हें Python list में parse करे
3. हर element को in-place double करे (2 से multiply करे)
4. Modified list print करे

केवल Python code दें, कोई explanation नहीं।""",

        "turn2": """अच्छा। अब -compare flag जोड़ें:
- अगर sys.argv[1] == "-compare" हो तो sys.argv[2] से comma-separated integers लें
- Original list बनाएं, फिर list() से copy बनाएं
- Original list को in-place double करें
- Print करें: doubled original list, unchanged copy, == से equality, is से identity

केवल पूरा updated Python code दें।""",

        "turn3": """Run किए बिना बताएं — इस command का exact output क्या होगा:

python script.py -compare "3,7,2"

हर line का output बताएं:
- Line 1: doubling के बाद original list
- Line 2: copy list
- Line 3: == का result
- Line 4: is का result

== और is के results अलग-अलग क्यों हैं — reasoning दिखाएं। मैं run करके verify करूंगा।""",
    },
}

# ──────────────────────────────────────────────
# ENGINE (do not edit below)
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

if len(sys.argv) < 2 or sys.argv[1] not in TASKS:
    print("Usage: python3 new_prompts.py <task>")
    print("Available tasks:")
    for key, val in TASKS.items():
        print(f"  {key:25s} — {val['label']}")
    sys.exit(1)

chosen = TASKS[sys.argv[1]]
print(f"\n>>> Task: {chosen['label']} <<<")

history = []
replies = []

for i, (key, label) in enumerate([("turn1","TURN 1"),("turn2","TURN 2"),("turn3","TURN 3 — FAIL HERE")], 1):
    divider(f"{label} — PROMPT")
    print(chosen[key])
    history.append({"role": "user", "content": chosen[key]})
    reply = call_api(history)
    history.append({"role": "assistant", "content": reply})
    replies.append(reply)
    divider(f"{label} — MODEL REPLY")
    print(reply)

divider("CORRECT ANSWERS")
print(chosen["answer"])

out = {
    "model": MODEL,
    "task": chosen["label"],
    "conversation": history
}
fname = f"output_{sys.argv[1]}.json"
with open(fname, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(f"\n✓ Saved to {fname}")
