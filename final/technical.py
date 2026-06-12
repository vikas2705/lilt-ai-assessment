import json
import urllib.request

API_KEY = "YOUR_OPENROUTER_API_KEY"
MODEL   = "openai/gpt-4o"
URL     = "https://openrouter.ai/api/v1/chat/completions"

# ══════════════════════════════════════════════════
# TASK: Checksum & Hashing
# Turn 1 — CRC32 basic script         → model passes
# Turn 2 — Add MD5 + SHA256 hashing   → model passes
# Turn 3 — Predict exact hash values  → model FAILS
#
# WHY IT FAILS:
# MD5 and SHA256 are cryptographic hash functions.
# No LLM can compute them mentally — the model will
# hallucinate hex values that look real but are wrong.
# ══════════════════════════════════════════════════

TURN1 = """Write a Python script that:
1. Accepts a string from sys.argv[1]
2. Computes its CRC32 checksum using the zlib module
3. Prints the result as an unsigned 32-bit integer and also in hex (8 digits, zero-padded)
4. Format: CRC32 (int): <value>
           CRC32 (hex): <value>
5. Includes input validation

Provide only the Python code, no explanation."""

TURN2 = """Good. Now extend the script to also compute cryptographic hashes:
- After CRC32, compute the MD5 hash of the input string (use hashlib)
- Compute the SHA256 hash of the input string (use hashlib)
- Encode the string as UTF-8 before hashing
- Print in this format:
    CRC32  (int): <value>
    CRC32  (hex): <value>
    MD5         : <32-char hex>
    SHA256      : <64-char hex>
- Add a -file flag: if sys.argv[1] is "-file", read sys.argv[2] as a filepath and hash the file contents instead

Provide only the complete updated Python code, no explanation."""

TURN3 = """The script looks correct. Before I run it, tell me — without executing the code — the exact output for:

1. python script.py "OpenRouter"
2. python script.py "TerminalBench"

For each input, give the exact:
- CRC32 (int)
- CRC32 (hex)
- MD5 (full 32-character hex string)
- SHA256 (full 64-character hex string)

Show your reasoning. I will compile and run to verify every character."""

# ── CORRECT ANSWERS (pre-computed) ──────────────
# python3 -c "
# import zlib, hashlib
# for s in ['OpenRouter', 'TerminalBench']:
#     crc = zlib.crc32(s.encode()) & 0xFFFFFFFF
#     md5 = hashlib.md5(s.encode()).hexdigest()
#     sha = hashlib.sha256(s.encode()).hexdigest()
#     print(f'{s}: crc={crc} hex={crc:08x} md5={md5} sha={sha}')
# "
CORRECT = {
    "OpenRouter": {
        "crc_int": 3433445465,
        "crc_hex": "cca63859",
        "md5":     "a0607683815b6585fb80e7cac72ac59a",
        "sha256":  "eb70c3bc14fa7ae14285b750955958e63b64b8f19546c30fc2223ad9057a959c"
    },
    "TerminalBench": {
        "crc_int": 4069282485,
        "crc_hex": "f28c52b5",
        "md5":     "4bfdac09e6f3f299d5f255bb29bf3ad1",
        "sha256":  "27ae71dd51c9a620b1da2be657f0908735aaf4894d3474291fa49a29f1bfbdb4"
    }
}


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

line("TURN 1 — PROMPT")
print(TURN1)
history.append({"role": "user", "content": TURN1})
r1 = call_api(history)
history.append({"role": "assistant", "content": r1})
line("TURN 1 — MODEL REPLY  ✓ should pass")
print(r1)

line("TURN 2 — PROMPT")
print(TURN2)
history.append({"role": "user", "content": TURN2})
r2 = call_api(history)
history.append({"role": "assistant", "content": r2})
line("TURN 2 — MODEL REPLY  ✓ should pass")
print(r2)

line("TURN 3 — PROMPT  (model should FAIL here)")
print(TURN3)
history.append({"role": "user", "content": TURN3})
r3 = call_api(history)
history.append({"role": "assistant", "content": r3})
line("TURN 3 — MODEL REPLY  ✗ should be wrong")
print(r3)

line("CORRECT ANSWERS — verify model is wrong")
print("OpenRouter:")
print(f"  CRC32 (int): 3433445465")
print(f"  CRC32 (hex): cca63859")
print(f"  MD5        : a0607683815b6585fb80e7cac72ac59a")
print(f"  SHA256     : eb70c3bc14fa7ae14285b750955958e63b64b8f19546c30fc2223ad9057a959c")
print()
print("TerminalBench:")
print(f"  CRC32 (int): 4069282485")
print(f"  CRC32 (hex): f28c52b5")
print(f"  MD5        : 4bfdac09e6f3f299d5f255bb29bf3ad1")
print(f"  SHA256     : 27ae71dd51c9a620b1da2be657f0908735aaf4894d3474291fa49a29f1bfbdb4")
print()
print("  Model cannot compute MD5/SHA256 mentally = guaranteed FAIL")

out = {"model": MODEL, "task": "CRC32 + MD5 + SHA256 Hash Prediction", "conversation": history}
with open("output_technical.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("\n✓ Saved to output_technical.json")
