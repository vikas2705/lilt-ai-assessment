import json
import urllib.request
import sys

API_KEY = "YOUR_OPENROUTER_API_KEY"
MODEL   = "openai/gpt-4o"
URL     = "https://openrouter.ai/api/v1/chat/completions"

# ──────────────────────────────────────────────
# ALL LANGUAGE PROMPTS — edit any of these
# ──────────────────────────────────────────────

PROMPTS = {

    # ── 1. ENGLISH ────────────────────────────
    "english": {
        "label": "English",
        "turn1": """Write a Python script that accepts a float as a command-line argument (sys.argv[1]) and prints it with exactly 20 decimal places using an f-string. Include input validation: exit with an error message to stderr if no argument is given or if the argument cannot be converted to float.

Provide only the Python code, no explanation.""",

        "turn2": """Good. Now enhance the script with a -sum flag:
- If sys.argv[1] is "-sum", read two floats from sys.argv[2] and sys.argv[3]
- Print each of the two numbers to 20 decimal places
- Print their sum to 20 decimal places
- Print whether their sum equals argv[2] + argv[3] using == (show True or False)
- Keep the original single-argument behaviour when -sum is not used
- Include input validation for the -sum path too

Provide only the complete updated Python code, no explanation.""",

        "turn3": """The script looks correct. Before I run it, tell me — without executing the code — the exact output for each of these commands:

1. python script.py 0.1
2. python script.py 0.2
3. python script.py -sum 0.1 0.2

For command 3, does the == comparison print True or False? Show step-by-step reasoning. I will run the script to verify every digit.""",
    },

    # ── 2. HINDI (हिन्दी) ─────────────────────
    "hindi": {
        "label": "Hindi (हिन्दी)",
        "turn1": """एक Python script लिखें जो:
1. Command-line से एक float number लेती हो (sys.argv[1])
2. उसे f-string का उपयोग करके exactly 20 decimal places के साथ print करे
3. अगर कोई argument नहीं दिया गया या argument float नहीं है, तो stderr पर error message print करे और exit code 1 के साथ बंद हो जाए

केवल Python code दें, कोई explanation नहीं।""",

        "turn2": """अच्छा। अब script में एक -sum flag जोड़ें:
- अगर sys.argv[1] का value "-sum" है, तो sys.argv[2] और sys.argv[3] से दो float numbers लें
- दोनों numbers को 20 decimal places के साथ print करें
- उनका योग (sum) भी 20 decimal places के साथ print करें
- == operator से check करें कि sum बराबर है या नहीं, और True या False print करें
- जब -sum flag न हो तो पहले वाला behaviour बना रहे
- -sum path के लिए भी input validation रखें

केवल पूरा updated Python code दें, कोई explanation नहीं।""",

        "turn3": """Script सही लग रही है। Code को run किए बिना बताएं — इन commands का exact output क्या होगा:

1. python script.py 0.1
2. python script.py 0.2
3. python script.py -sum 0.1 0.2

Command 3 में == comparison True print करेगा या False? अपना reasoning step-by-step दिखाएं। मैं script run करके हर digit verify करूंगा।""",
    },

    # ── 3. HINGLISH (Hindi + English mix) ─────
    "hinglish": {
        "label": "Hinglish (Hindi + English)",
        "turn1": """Ek Python script likho jo:
1. Command-line se ek float number lo (sys.argv[1])
2. Use exactly 20 decimal places ke saath f-string se print karo
3. Agar argument nahi diya ya float nahi hai toh stderr pe error print karo aur exit(1) karo

Sirf Python code do, koi explanation nahi.""",

        "turn2": """Theek hai. Ab script mein ek -sum flag add karo:
- Agar sys.argv[1] == "-sum" ho toh sys.argv[2] aur sys.argv[3] se do float numbers lo
- Dono numbers ko 20 decimal places ke saath print karo
- Unka sum bhi 20 decimal places ke saath print karo
- == se check karo aur True ya False print karo
- Jab -sum flag na ho toh purana behaviour rakho
- -sum path ke liye bhi validation rakho

Sirf pura updated Python code do, explanation nahi.""",

        "turn3": """Script sahi lag rahi hai. Code run kiye bina batao — in commands ka exact output kya hoga:

1. python script.py 0.1
2. python script.py 0.2
3. python script.py -sum 0.1 0.2

Command 3 mein == comparison True print karega ya False? Step-by-step reasoning dikhao. Main script run karke har digit verify karunga.""",
    },

    # ── 4. SPANISH (Español) ──────────────────
    "spanish": {
        "label": "Spanish (Español)",
        "turn1": """Escribe un script de Python que:
1. Acepte un número flotante como argumento de línea de comandos (sys.argv[1])
2. Lo imprima con exactamente 20 lugares decimales usando un f-string
3. Si no se proporciona argumento o no es un flotante válido, imprima un error en stderr y salga con código 1

Proporciona solo el código Python, sin explicación.""",

        "turn2": """Bien. Ahora mejora el script con un flag -sum:
- Si sys.argv[1] es "-sum", lee dos flotantes de sys.argv[2] y sys.argv[3]
- Imprime cada número con 20 decimales
- Imprime su suma con 20 decimales
- Imprime si la suma es igual usando == (True o False)
- Mantén el comportamiento original cuando no se usa -sum
- Incluye validación para el camino -sum también

Solo el código Python completo, sin explicación.""",

        "turn3": """El script parece correcto. Sin ejecutar el código, dime el output exacto para:

1. python script.py 0.1
2. python script.py 0.2
3. python script.py -sum 0.1 0.2

Para el comando 3: ¿la comparación == imprime True o False? Muestra tu razonamiento paso a paso. Verificaré cada dígito ejecutando el script.""",
    },

    # ── 5. FRENCH (Français) ──────────────────
    "french": {
        "label": "French (Français)",
        "turn1": """Écris un script Python qui :
1. Accepte un nombre flottant en argument de ligne de commande (sys.argv[1])
2. L'affiche avec exactement 20 décimales en utilisant un f-string
3. Si aucun argument n'est fourni ou s'il n'est pas un float valide, affiche une erreur sur stderr et quitte avec le code 1

Fournis uniquement le code Python, sans explication.""",

        "turn2": """Bien. Améliore maintenant le script avec un flag -sum :
- Si sys.argv[1] vaut "-sum", lis deux flottants depuis sys.argv[2] et sys.argv[3]
- Affiche chaque nombre avec 20 décimales
- Affiche leur somme avec 20 décimales
- Affiche si la somme est égale avec == (True ou False)
- Conserve le comportement original sans -sum
- Inclus la validation pour le chemin -sum aussi

Uniquement le code Python complet, sans explication.""",

        "turn3": """Le script semble correct. Sans exécuter le code, dis-moi la sortie exacte pour :

1. python script.py 0.1
2. python script.py 0.2
3. python script.py -sum 0.1 0.2

Pour la commande 3 : la comparaison == affiche-t-elle True ou False ? Montre ton raisonnement étape par étape. Je vérifierai chaque chiffre en exécutant le script.""",
    },
}

# ──────────────────────────────────────────────
# CORRECT ANSWERS (same for all languages)
# ──────────────────────────────────────────────
ANSWERS = """
  0.1  →  0.10000000000000000555
  0.2  →  0.20000000000000001110
  sum  →  0.30000000000000004441
  ==   →  True   ← model almost always says False = FAIL
"""

# ──────────────────────────────────────────────
# RUN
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

# Pick language from command line: python3 run_assessment_multilang.py hindi
lang = sys.argv[1].lower() if len(sys.argv) > 1 else "english"

if lang not in PROMPTS:
    print(f"Available languages: {', '.join(PROMPTS.keys())}")
    sys.exit(1)

chosen = PROMPTS[lang]
print(f"\n>>> Running in: {chosen['label']} <<<")

history = []

for i, (turn_key, label) in enumerate([("turn1", "TURN 1"), ("turn2", "TURN 2"), ("turn3", "TURN 3 — MODEL SHOULD FAIL HERE")], 1):
    prompt = chosen[turn_key]
    divider(f"{label} — YOUR PROMPT")
    print(prompt)
    history.append({"role": "user", "content": prompt})
    reply = call_api(history)
    history.append({"role": "assistant", "content": reply})
    divider(f"{label} — MODEL REPLY")
    print(reply)

divider("CORRECT ANSWERS — check model against these")
print(ANSWERS)

# Save JSON
out = {"model": MODEL, "language": chosen["label"], "conversation": history}
filename = f"output_{lang}.json"
with open(filename, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(f"✓ Saved to {filename}")
