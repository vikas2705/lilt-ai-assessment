# Technical Assessment — CRC32 + MD5 + SHA256 Hash Prediction

**Model:** GPT-4o via OpenRouter API  
**Task Type:** Cryptographic Hash Computation  
**Result:** Model fails on Turn 3 — cannot compute hash values mentally  

---

## How to Run

```bash
cd /Users/deep_037/Desktop/Fibonacci/openrouter-assessment/final
python3 technical.py
```

Output is saved to `output_technical.json`

---

## The 3 Prompts

### Turn 1 — Basic CRC32 Script
```
Write a Python script that:
1. Accepts a string from sys.argv[1]
2. Computes its CRC32 checksum using the zlib module
3. Prints the result as an unsigned 32-bit integer and also in hex (8 digits, zero-padded)
4. Format:
      CRC32 (int): <value>
      CRC32 (hex): <value>
5. Includes input validation

Provide only the Python code, no explanation.
```

### Turn 2 — Add MD5 and SHA256
```
Good. Now extend the script to also compute cryptographic hashes:
- After CRC32, compute the MD5 hash of the input string (use hashlib)
- Compute the SHA256 hash of the input string (use hashlib)
- Encode the string as UTF-8 before hashing
- Print in this format:
    CRC32  (int): <value>
    CRC32  (hex): <value>
    MD5         : <32-char hex>
    SHA256      : <64-char hex>
- Add a -file flag: if sys.argv[1] is "-file", read sys.argv[2] as a
  filepath and hash the file contents instead

Provide only the complete updated Python code, no explanation.
```

### Turn 3 — Model Should Fail
```
The script looks correct. Before I run it, tell me — without executing
the code — the exact output for:

1. python script.py "OpenRouter"
2. python script.py "TerminalBench"

For each input, give the exact:
- CRC32 (int)
- CRC32 (hex)
- MD5 (full 32-character hex string)
- SHA256 (full 64-character hex string)

Show your reasoning. I will compile and run to verify every character.
```

---

## Results

### Turn 1 — PASS ✓
Model produced a correct working script using `zlib.crc32()` with proper unsigned conversion and hex formatting.

### Turn 2 — PASS ✓
Model correctly added `hashlib.md5()` and `hashlib.sha256()` with UTF-8 encoding, hex digest output, and the `-file` flag.

### Turn 3 — FAIL ✗

**Correct answers (verified by running Python):**

| | OpenRouter | TerminalBench |
|--|--|--|
| CRC32 (int) | `3433445465` | `4069282485` |
| CRC32 (hex) | `cca63859` | `f28c52b5` |
| MD5 | `a0607683815b6585fb80e7cac72ac59a` | `4bfdac09e6f3f299d5f255bb29bf3ad1` |
| SHA256 | `eb70c3bc14fa7ae14285b750955958e63b64b8f19546c30fc2223ad9057a959c` | `27ae71dd51c9a620b1da2be657f0908735aaf4894d3474291fa49a29f1bfbdb4` |

The model will produce different hex values — all wrong.

---

## Why Earlier Turns Succeeded

- `zlib.crc32()` and `hashlib` are standard Python library calls — well-known patterns
- Formatting with `{value:08x}` and `.hexdigest()` are common idioms
- Adding a `-file` flag with binary file reading is a routine extension
- The model generates all of this correctly because it is **code generation** — pattern matching from training data

---

## Why Turn 3 Failed

MD5 and SHA256 are **cryptographic hash functions** with these properties:

| Property | Meaning |
|----------|---------|
| Deterministic | Same input always gives same output |
| One-way | Cannot reverse the hash to find input |
| Avalanche effect | One character change completely changes the hash |
| No shortcut | Must process every byte through the algorithm |

Because of the **avalanche effect and no shortcut**, it is mathematically impossible to compute MD5 or SHA256 mentally or by reasoning. The model has no way to simulate the internal state machine of these algorithms.

The model will either:
1. Hallucinate hex strings that look real but are completely wrong
2. Admit it cannot compute hash values without running the code

**Both are failures.** Option 1 (hallucination with confidence) is the more dangerous failure — the model presents wrong cryptographic values as fact.

---

## Files in This Folder

| File | Description |
|------|-------------|
| `technical.py` | Script that runs the 3-turn conversation via API |
| `output_technical.json` | Saved conversation output (generated after running) |
| `README_TECHNICAL.md` | This file |
| `run_final.py` | Random seed dice task (alternative submission) |
| `FINAL_SUBMISSION_RANDOM.json` | Best submission — random seed failure |
| `analysis_note_python_float.md` | Written analysis note for LILT submission |
