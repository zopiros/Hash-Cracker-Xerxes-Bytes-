#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════╗
║          Hash Cracker — Xerxes Bytes                 ║
║     MD5 · SHA1 · SHA256 · SHA512 Wordlist Cracker    ║
║       Educational tool — authorized use only         ║
╚══════════════════════════════════════════════════════╝

USAGE:
  python3 hash_cracker.py                              # منو تعاملی
  python3 hash_cracker.py --hash <HASH>                # شناسایی خودکار
  python3 hash_cracker.py --hash <HASH> -w rockyou.txt # با wordlist
  python3 hash_cracker.py --hash <HASH> --algo md5     # با الگوریتم مشخص
  python3 hash_cracker.py --identify <HASH>            # فقط شناسایی نوع
  python3 hash_cracker.py --generate -t "hello" --all  # تولید همه hashها
"""

import hashlib
import argparse
import sys
import time
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime


# ─── رنگ‌بندی ترمینال ───────────────────────────────────────────────────────
class Color:
    GREEN   = "\033[92m"
    RED     = "\033[91m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"


# ─── الگوریتم‌های پشتیبانی‌شده ──────────────────────────────────────────────
SUPPORTED_ALGOS = {
    "md5":    (32,  hashlib.md5),
    "sha1":   (40,  hashlib.sha1),
    "sha256": (64,  hashlib.sha256),
    "sha512": (128, hashlib.sha512),
}

# ─── wordlist داخلی (برای تست بدون فایل) ────────────────────────────────────
BUILTIN_WORDLIST = [
    "password", "123456", "12345678", "qwerty", "abc123",
    "monkey", "1234567", "letmein", "trustno1", "dragon",
    "baseball", "iloveyou", "master", "sunshine", "ashley",
    "bailey", "passw0rd", "shadow", "123123", "654321",
    "superman", "qazwsx", "michael", "football", "password1",
    "admin", "welcome", "hello", "charlie", "donald",
    "password123", "qwerty123", "1q2w3e4r", "123qwe",
    "zxcvbnm", "test", "root", "toor", "pass", "secret",
    "hunter2", "correct horse battery staple", "letmein1",
    "god", "sex", "love", "money", "batman", "access",
]


def banner():
    print(f"""
{Color.CYAN}{Color.BOLD}
  ██╗  ██╗ █████╗ ███████╗██╗  ██╗
  ██║  ██║██╔══██╗██╔════╝██║  ██║
  ███████║███████║███████╗███████║
  ██╔══██║██╔══██║╚════██║██╔══██║
  ██║  ██║██║  ██║███████║██║  ██║
  ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
  ██████╗██████╗  █████╗  ██████╗██╗  ██╗███████╗██████╗
  ██╔════╝██╔══██╗██╔══██╗██╔════╝██║ ██╔╝██╔════╝██╔══██╗
  ██║     ██████╔╝███████║██║     █████╔╝ █████╗  ██████╔╝
  ██║     ██╔══██╗██╔══██║██║     ██╔═██╗ ██╔══╝  ██╔══██╗
  ╚██████╗██║  ██║██║  ██║╚██████╗██║  ██╗███████╗██║  ██║
   ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
{Color.RESET}
{Color.YELLOW}              Xerxes Bytes — Hash Cracker v1.0{Color.RESET}
{Color.CYAN}         MD5  ·  SHA1  ·  SHA256  ·  SHA512{Color.RESET}
""")


# ══════════════════════════════════════════════════════
#   بخش اول: HASH GENERATOR
# ══════════════════════════════════════════════════════

def generate_hash(text: str, algo: str) -> str:
    """
    تولید hash از یه متن

    چطور کار می‌کنه:
    - متن رو به bytes تبدیل می‌کنیم (encode)
    - تابع hash الگوریتم رو صدا می‌زنیم
    - خروجی hexadecimal می‌گیریم

    نکته مهم: hash یک‌طرفه‌ست — نمی‌شه از hash به متن اصلی رسید
    به همین دلیل باید wordlist امتحان کنیم
    """
    algo = algo.lower()
    if algo not in SUPPORTED_ALGOS:
        raise ValueError(f"Unsupported algorithm: {algo}")

    _, hash_func = SUPPORTED_ALGOS[algo]
    return hash_func(text.encode('utf-8')).hexdigest()


def identify_hash(hash_str: str) -> list:
    """
    شناسایی نوع hash بر اساس طول

    هر الگوریتم خروجی با طول ثابت داره:
    MD5    = 32 کاراکتر hex
    SHA1   = 40 کاراکتر hex
    SHA256 = 64 کاراکتر hex
    SHA512 = 128 کاراکتر hex
    """
    hash_len = len(hash_str.strip())
    candidates = []

    for algo, (length, _) in SUPPORTED_ALGOS.items():
        if hash_len == length:
            # بررسی اینکه فقط hex داره
            try:
                int(hash_str, 16)
                candidates.append(algo)
            except ValueError:
                pass

    return candidates


def print_hash_info(hash_str: str):
    """نمایش اطلاعات hash"""
    candidates = identify_hash(hash_str)
    print(f"\n  {Color.BOLD}Hash Analysis:{Color.RESET}")
    print(f"  Hash   : {Color.CYAN}{hash_str}{Color.RESET}")
    print(f"  Length : {len(hash_str)} characters")

    if candidates:
        print(f"  Type   : {Color.GREEN}{' / '.join(candidates).upper()}{Color.RESET}")
    else:
        print(f"  Type   : {Color.RED}Unknown / Unsupported{Color.RESET}")

    return candidates


# ══════════════════════════════════════════════════════
#   بخش دوم: HASH CRACKER
# ══════════════════════════════════════════════════════

def crack_single(word: str, target_hash: str, algo: str) -> str | None:
    """
    امتحان کردن یه کلمه

    این تابع در thread جداگانه اجرا میشه:
    1. کلمه رو hash می‌کنیم
    2. با target hash مقایسه می‌کنیم
    3. اگه برابر بود → پیدا شد!
    """
    try:
        if generate_hash(word, algo) == target_hash.lower():
            return word
        # امتحان با حروف بزرگ هم
        if generate_hash(word.capitalize(), algo) == target_hash.lower():
            return word.capitalize()
        if generate_hash(word.upper(), algo) == target_hash.lower():
            return word.upper()
    except Exception:
        pass
    return None


def crack_hash(
    target_hash: str,
    algo: str,
    wordlist_path: str = None,
    threads: int = 50,
    verbose: bool = False
) -> dict:
    """
    اصلی‌ترین تابع: crack کردن hash با wordlist

    روش کار:
    1. wordlist رو می‌خونیم (یا از built-in استفاده می‌کنیم)
    2. هر کلمه رو hash می‌کنیم
    3. با target hash مقایسه می‌کنیم
    4. با threading سرعت رو بالا می‌بریم
    """
    result = {
        "found":      False,
        "plaintext":  None,
        "algo":       algo,
        "attempts":   0,
        "elapsed":    0.0,
        "speed":      0,
    }

    # ─── بارگذاری wordlist ───────────────────────────────────────────────────
    if wordlist_path:
        if not os.path.exists(wordlist_path):
            print(f"\n  {Color.RED}[!] Wordlist not found: {wordlist_path}{Color.RESET}")
            return result

        print(f"\n  {Color.CYAN}[*] Loading wordlist: {wordlist_path}{Color.RESET}")
        try:
            with open(wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
                words = [line.strip() for line in f if line.strip()]
        except PermissionError:
            print(f"  {Color.RED}[!] Permission denied: {wordlist_path}{Color.RESET}")
            return result

        print(f"  {Color.CYAN}[*] Loaded {len(words):,} words{Color.RESET}")
    else:
        words = BUILTIN_WORDLIST
        print(f"\n  {Color.YELLOW}[*] Using built-in wordlist ({len(words)} common passwords){Color.RESET}")
        print(f"  {Color.YELLOW}[*] Tip: use -w rockyou.txt for better results{Color.RESET}")

    target_hash = target_hash.lower().strip()
    total       = len(words)
    start_time  = time.time()
    found_word  = None

    print(f"\n  {Color.BOLD}[*] Starting crack — algo={algo.upper()} | "
          f"threads={threads} | words={total:,}{Color.RESET}\n")

    # ─── اسکن با ThreadPoolExecutor ──────────────────────────────────────────
    try:
        with ThreadPoolExecutor(max_workers=threads) as executor:
            futures = {
                executor.submit(crack_single, word, target_hash, algo): word
                for word in words
            }

            checked = 0
            for future in as_completed(futures):
                checked += 1
                match = future.result()

                # نمایش progress هر ۵۰۰ کلمه
                if checked % 500 == 0 or checked == total:
                    elapsed = time.time() - start_time
                    speed   = int(checked / elapsed) if elapsed > 0 else 0
                    pct     = int((checked / total) * 30)
                    bar     = "█" * pct + "░" * (30 - pct)
                    print(
                        f"\r  [{Color.CYAN}{bar}{Color.RESET}] "
                        f"{checked:,}/{total:,}  "
                        f"{Color.YELLOW}{speed:,}/s{Color.RESET}",
                        end="", flush=True
                    )

                if verbose and checked % 100 == 0:
                    word = futures[future]
                    print(f"\n  Testing: {word[:40]}", end="")

                if match:
                    found_word = match
                    # لغو بقیه taskها
                    for f in futures:
                        f.cancel()
                    break

    except KeyboardInterrupt:
        print(f"\n\n  {Color.YELLOW}[!] Interrupted by user{Color.RESET}")

    elapsed = time.time() - start_time
    speed   = int(result["attempts"] / elapsed) if elapsed > 0 else 0

    print(f"\r  {'─' * 55}")

    result["attempts"] = checked if 'checked' in dir() else 0
    result["elapsed"]  = elapsed
    result["speed"]    = int(result["attempts"] / elapsed) if elapsed > 0 else 0

    if found_word:
        result["found"]     = True
        result["plaintext"] = found_word

    return result


def print_crack_result(result: dict, target_hash: str):
    """نمایش نتیجه crack"""
    print(f"\n  {Color.BOLD}Results:{Color.RESET}")
    print(f"  {'─' * 45}")
    print(f"  Hash      : {Color.CYAN}{target_hash}{Color.RESET}")
    print(f"  Algorithm : {result['algo'].upper()}")
    print(f"  Attempts  : {result['attempts']:,}")
    print(f"  Time      : {result['elapsed']:.2f}s")
    print(f"  Speed     : {result['speed']:,} hashes/sec")
    print(f"  {'─' * 45}")

    if result["found"]:
        print(f"\n  {Color.GREEN}{Color.BOLD}[+] CRACKED!{Color.RESET}")
        print(f"  {Color.GREEN}Plaintext : {result['plaintext']}{Color.RESET}\n")
    else:
        print(f"\n  {Color.RED}[-] Not found in wordlist{Color.RESET}")
        print(f"  {Color.YELLOW}[*] Try a larger wordlist (e.g. rockyou.txt){Color.RESET}\n")


# ══════════════════════════════════════════════════════
#   بخش سوم: منو تعاملی
# ══════════════════════════════════════════════════════

def interactive_generate():
    """منو تولید hash"""
    print(f"\n{Color.CYAN}{'─'*50}{Color.RESET}")
    print(f"{Color.BOLD}  HASH GENERATOR{Color.RESET}")
    print(f"{Color.CYAN}{'─'*50}{Color.RESET}\n")

    text = input("  Enter text to hash: ").strip()
    if not text:
        print(f"  {Color.RED}Empty input.{Color.RESET}")
        return

    print(f"\n  {Color.BOLD}Hash values for: {Color.CYAN}{text}{Color.RESET}\n")
    print(f"  {'─' * 55}")

    for algo in SUPPORTED_ALGOS:
        h = generate_hash(text, algo)
        print(f"  {Color.YELLOW}{algo.upper():<8}{Color.RESET} {Color.GREEN}{h}{Color.RESET}")

    print(f"  {'─' * 55}")
    print(f"\n  {Color.CYAN}[*] Note: hashing is one-way — you cannot reverse a hash{Color.RESET}")
    print(f"  {Color.CYAN}[*] That's why we use wordlists to crack them!\n{Color.RESET}")


def interactive_crack():
    """منو crack hash"""
    print(f"\n{Color.CYAN}{'─'*50}{Color.RESET}")
    print(f"{Color.BOLD}  HASH CRACKER{Color.RESET}")
    print(f"{Color.CYAN}{'─'*50}{Color.RESET}\n")

    target = input("  Enter hash to crack: ").strip()
    if not target:
        print(f"  {Color.RED}Empty input.{Color.RESET}")
        return

    # شناسایی خودکار
    candidates = print_hash_info(target)

    if not candidates:
        print(f"\n  {Color.RED}[!] Cannot identify hash type.{Color.RESET}")
        algo = input("  Enter algorithm manually (md5/sha1/sha256/sha512): ").strip().lower()
        if algo not in SUPPORTED_ALGOS:
            print(f"  {Color.RED}Unsupported algorithm.{Color.RESET}")
            return
    elif len(candidates) == 1:
        algo = candidates[0]
        print(f"\n  {Color.GREEN}[*] Auto-detected: {algo.upper()}{Color.RESET}")
    else:
        print(f"\n  Possible algorithms: {', '.join(c.upper() for c in candidates)}")
        algo = input(f"  Choose algorithm: ").strip().lower()
        if algo not in candidates:
            algo = candidates[0]

    # wordlist
    wordlist = input(
        f"\n  Wordlist path (Enter for built-in): "
    ).strip() or None

    # threads
    try:
        t_input = input("  Threads (default 50): ").strip()
        threads = int(t_input) if t_input else 50
    except ValueError:
        threads = 50

    # اجرا
    result = crack_hash(target, algo, wordlist, threads)
    print_crack_result(result, target)


def interactive_identify():
    """منو شناسایی hash"""
    print(f"\n{Color.CYAN}{'─'*50}{Color.RESET}")
    print(f"{Color.BOLD}  HASH IDENTIFIER{Color.RESET}")
    print(f"{Color.CYAN}{'─'*50}{Color.RESET}\n")

    target = input("  Enter hash: ").strip()
    if not target:
        return

    candidates = print_hash_info(target)

    if candidates:
        print(f"\n  {Color.GREEN}This is most likely: {candidates[0].upper()}{Color.RESET}\n")
    else:
        print(f"\n  {Color.RED}Unknown hash type.{Color.RESET}\n")


def main_menu():
    print(f"\n{Color.CYAN}{'─'*50}{Color.RESET}")
    print(f"  {Color.BOLD}Choose an option:{Color.RESET}\n")
    print(f"  {Color.GREEN}1{Color.RESET}  Generate hash")
    print(f"  {Color.CYAN}2{Color.RESET}  Crack hash (wordlist attack)")
    print(f"  {Color.YELLOW}3{Color.RESET}  Identify hash type")
    print(f"  {Color.RED}0{Color.RESET}  Exit")
    print(f"{Color.CYAN}{'─'*50}{Color.RESET}\n")

    choice = input("  Choice: ").strip()

    if choice == "1":
        interactive_generate()
    elif choice == "2":
        interactive_crack()
    elif choice == "3":
        interactive_identify()
    elif choice == "0":
        print(f"\n  {Color.CYAN}Goodbye — keep hacking (ethically)!{Color.RESET}\n")
        sys.exit(0)
    else:
        print(f"  {Color.RED}Invalid choice.{Color.RESET}")


def main():
    banner()

    parser = argparse.ArgumentParser(
        description="Hash Cracker — Xerxes Bytes"
    )
    parser.add_argument("--hash",     type=str, help="Hash to crack or identify")
    parser.add_argument("--identify", type=str, help="Identify hash type only")
    parser.add_argument("--generate", action="store_true", help="Generate hashes")
    parser.add_argument("-t", "--text",   type=str,         help="Text to hash")
    parser.add_argument("-w", "--wordlist",type=str,        help="Path to wordlist file")
    parser.add_argument("--algo",     type=str, default=None,
                        choices=list(SUPPORTED_ALGOS.keys()),
                        help="Hash algorithm (auto-detected if not set)")
    parser.add_argument("--threads",  type=int, default=50, help="Threads (default: 50)")
    parser.add_argument("--all",      action="store_true",  help="Show all hash types")
    parser.add_argument("-v","--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    # ─── generate ─────────────────────────────────────────────────────────────
    if args.generate:
        text = args.text or input(f"  {Color.YELLOW}Text to hash: {Color.RESET}").strip()
        if args.all or not args.algo:
            print(f"\n  {Color.BOLD}Hash values for: {Color.CYAN}{text}{Color.RESET}\n")
            for algo in SUPPORTED_ALGOS:
                h = generate_hash(text, algo)
                print(f"  {Color.YELLOW}{algo.upper():<8}{Color.RESET} {Color.GREEN}{h}{Color.RESET}")
        else:
            h = generate_hash(text, args.algo)
            print(f"\n  {Color.GREEN}{args.algo.upper()}: {h}{Color.RESET}\n")
        return

    # ─── identify ─────────────────────────────────────────────────────────────
    if args.identify:
        print_hash_info(args.identify)
        return

    # ─── crack ────────────────────────────────────────────────────────────────
    if args.hash:
        candidates = print_hash_info(args.hash)

        algo = args.algo
        if not algo:
            if candidates:
                algo = candidates[0]
                print(f"\n  {Color.GREEN}[*] Auto-detected: {algo.upper()}{Color.RESET}")
            else:
                print(f"\n  {Color.RED}Cannot identify hash. Use --algo to specify.{Color.RESET}")
                return

        result = crack_hash(
            target_hash   = args.hash,
            algo          = algo,
            wordlist_path = args.wordlist,
            threads       = args.threads,
            verbose       = args.verbose
        )
        print_crack_result(result, args.hash)
        return

    # ─── منو تعاملی ───────────────────────────────────────────────────────────
    main_menu()


if __name__ == "__main__":
    main()
