#!/usr/bin/env python3
"""
Password Strength Analyzer + Custom Wordlist Generator
Standard-library only (no external packages).
Ethical use only. For education/training.
"""

import argparse
import math
import re
from itertools import product

# ---- Simple built-in "common password" list ----
COMMON_PASSWORDS = {
    "123456","password","123456789","qwerty","abc123","111111","123123",
    "iloveyou","admin","welcome","monkey","dragon","letmein","login",
    "football","princess","qwerty123","1q2w3e4r","sunshine","000000"
}

# ---- Helpers ----------------------------------------------------------------
def char_pool_size(s: str) -> int:
    pools = 0
    if re.search(r"[a-z]", s): pools += 26
    if re.search(r"[A-Z]", s): pools += 26
    if re.search(r"\d",   s): pools += 10
    if re.search(r"[^a-zA-Z0-9]", s): pools += 33  # rough printable specials
    return max(pools, 1)

def has_sequence(s: str, k: int = 3) -> bool:
    s_lower = s.lower()
    keyboards = ["qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890"]
    for i in range(len(s_lower) - k + 1):
        chunk = s_lower[i:i+k]
        if all(ord(chunk[j+1]) - ord(chunk[j]) == 1 for j in range(len(chunk)-1)):
            return True
    for row in keyboards:
        for i in range(len(row) - k + 1):
            if row[i:i+k] in s_lower:
                return True
    return False

def repetitive(s: str, k: int = 3) -> bool:
    if re.search(r"(.)\1{" + str(k-1) + r",}", s):
        return True
    if re.search(r"(.+)\1", s):
        return True
    return False

def estimate_entropy_bits(pw: str) -> float:
    pool = char_pool_size(pw)
    base = len(pw) * math.log2(pool)
    penalty = 0.0
    if pw.lower() in COMMON_PASSWORDS:
        penalty += 40
    if len(pw) < 8:
        penalty += (8 - len(pw)) * 4
    if has_sequence(pw, 3): penalty += 8
    if repetitive(pw, 3):   penalty += 8
    classes = sum(bool(re.search(p, pw)) for p in [r"[a-z]", r"[A-Z]", r"\d", r"[^a-zA-Z0-9]"])
    if classes == 1: penalty += 12
    return max(base - penalty, 0.0)

def strength_bucket(bits: float) -> tuple[int, str]:
    if bits < 28:   return 0, "Very Weak"
    if bits < 36:   return 1, "Weak"
    if bits < 60:   return 2, "Fair"
    if bits < 80:   return 3, "Strong"
    return 4, "Very Strong"

def feedback_tips(pw: str) -> list[str]:
    tips = []
    if len(pw) < 12: tips.append("Use at least 12–16 characters.")
    if not re.search(r"[A-Z]", pw): tips.append("Add uppercase letters.")
    if not re.search(r"[a-z]", pw): tips.append("Add lowercase letters.")
    if not re.search(r"\d", pw):    tips.append("Include digits.")
    if not re.search(r"[^a-zA-Z0-9]", pw): tips.append("Include special characters.")
    if has_sequence(pw): tips.append("Avoid sequences like abc, 123, qwe.")
    if repetitive(pw):  tips.append("Avoid repeated patterns like aaa or ababab.")
    if pw.lower() in COMMON_PASSWORDS: tips.append("This is a common password. Change it completely.")
    if not tips:
        tips.append("Good job! Consider using a passphrase (4+ random words).")
    return tips

def rough_crack_time(bits: float) -> str:
    guesses = 2 ** bits
    hps = 1e4
    seconds = guesses / hps
    units = [("seconds", 60), ("minutes", 60), ("hours", 24), ("days", 365), ("years", 1e6)]
    value = seconds
    for name, div in units:
        if value < div:
            return f"~{value:,.2f} {name}"
        value /= div
    return "many millennia"

# ---- Wordlist generation -----------------------------------------------------
LEET_MAP = {
    "a": ["a", "@", "4"],
    "e": ["e", "3"],
    "i": ["i", "1", "!"],
    "o": ["o", "0"],
    "s": ["s", "5", "$"],
    "t": ["t", "7"],
    "g": ["g", "9"],
}

def leet_variants(word: str, max_per_word: int = 6) -> set[str]:
    idx_groups = []
    for ch in word.lower():
        idx_groups.append(LEET_MAP.get(ch, [ch]))
    variants = set()
    for combo in product(*idx_groups):
        variants.add("".join(combo))
        if len(variants) >= max_per_word:
            break
    return variants

def casing_variants(word: str) -> set[str]:
    return {word, word.lower(), word.upper(), word.capitalize()}

def join_variants(a: str, b: str) -> set[str]:
    seps = ["", ".", "_", "-", "@", "#"]
    out = set()
    for s in seps:
        out.add(a + s + b)
        out.add(b + s + a)
    return out

def year_suffixes(base_year: int = 1990, to_year: int = 2030) -> list[str]:
    ys = []
    for y in range(base_year, to_year + 1):
        ys.append(str(y))
        ys.append(str(y)[-2:])
    return ys

def digits_tail() -> list[str]:
    return ["1","12","123","1234","007","111","@123","!","!23"]

def sanitize_tokens(tokens: list[str]) -> list[str]:
    out = []
    for t in tokens:
        t = (t or "").strip()
        if t:
            out.append(t)
    return out

def build_wordlist(name="", dob="", pet="", extra=None, limit=5000) -> list[str]:
    extra = extra or []
    tokens = sanitize_tokens([name, dob, pet] + extra)
    base = set()

    for t in tokens:
        for cv in casing_variants(t):
            base.add(cv)
            for lv in leet_variants(cv, max_per_word=4):
                base.add(lv)

    joined = set()
    for i in range(len(tokens)):
        for j in range(i + 1, len(tokens)):
            for a in casing_variants(tokens[i]):
                for b in casing_variants(tokens[j]):
                    joined |= join_variants(a, b)

    ys = year_suffixes()
    tails = digits_tail()
    suffixed = set()
    for w in base | joined:
        for y in ys[:10]:
            suffixed.add(w + y)
        for t in tails:
            suffixed.add(w + t)

    wordlist = list(base | joined | suffixed)
    wordlist = sorted(set(wordlist), key=lambda x: (len(x), x))[:limit]
    return wordlist

# ---- Command Handlers --------------------------------------------------------
def cmd_check(password: str):
    bits = estimate_entropy_bits(password)
    score, label = strength_bucket(bits)
    tips = feedback_tips(password)
    print("\n=== Password Strength Report ===")
    print(f"Password        : {password}")
    print(f"Entropy (bits)  : {bits:.2f}")
    print(f"Score (0–4)     : {score} ({label})")
    print(f"Rough crack time: {rough_crack_time(bits)}")
    print("\nFeedback:")
    for t in tips:
        print(f"- {t}")

def cmd_wordlist(args):
    extras = args.extra or []
    wl = build_wordlist(
        name=args.name or "",
        dob=args.dob or "",
        pet=args.pet or "",
        extra=extras,
        limit=args.limit
    )
    with open(args.outfile, "w", encoding="utf-8") as f:
        f.write("\n".join(wl))
    print(f"[+] Wordlist written: {args.outfile}  ({len(wl)} entries)")

# ---- Main --------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Password Strength Analyzer & Custom Wordlist Generator (stdlib only)"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check", help="Analyze password strength")
    p_check.add_argument("-p", "--password", required=True, help="Password to analyze")

    p_wl = sub.add_parser("wordlist", help="Generate custom wordlist")
    p_wl.add_argument("--name", help="Name / nickname")
    p_wl.add_argument("--dob", help="Year or date string (e.g., 2000, 20000101)")
    p_wl.add_argument("--pet", help="Pet name")
    p_wl.add_argument("--extra", nargs="*", help="Extra tokens (college, hometown, company, etc.)")
    p_wl.add_argument("-o", "--outfile", default="custom_wordlist.txt", help="Output .txt file")
    p_wl.add_argument("--limit", type=int, default=5000, help="Max words to output")

    args = parser.parse_args()

    if args.cmd == "check":
        cmd_check(args.password)
    elif args.cmd == "wordlist":
        cmd_wordlist(args)

if __name__ == "__main__":
    main()
