# 🔓 Hash Cracker — Xerxes Bytes

> A command-line hash cracker supporting MD5, SHA1, SHA256, and SHA512 using wordlist attacks, with auto-detection and multi-threading.

Built and developed by **[Xerxes Bytes](https://github.com/zopiros)** — a student-driven cybersecurity group focused on scripting, vulnerability analysis, and hands-on security research.

---

## ⚡ Features

- **4 algorithms supported** — MD5, SHA1, SHA256, SHA512
- **Auto-detection** — identifies hash type from length automatically
- **Multi-threaded** — concurrent wordlist testing for maximum speed
- **Built-in wordlist** — 50 most common passwords for quick tests
- **External wordlist** — supports any wordlist file (rockyou.txt, etc.)
- **Hash generator** — generate hashes for any text, all algorithms at once
- **Case variations** — tests `word`, `Word`, and `WORD` automatically
- **Speed meter** — real-time hashes/sec counter

---

## 🛠️ Requirements

No external libraries — Python standard library only.

```bash
Python 3.6+
```

---

## 🚀 Usage

### Interactive menu
```bash
python3 hash_cracker.py
```

### Crack a hash (auto-detect algorithm)
```bash
python3 hash_cracker.py --hash 5f4dcc3b5aa765d61d8327deb882cf99
```

### Crack with external wordlist
```bash
python3 hash_cracker.py --hash 5f4dcc3b5aa765d61d8327deb882cf99 -w rockyou.txt
```

### Crack with specific algorithm
```bash
python3 hash_cracker.py --hash <HASH> --algo sha1 -w wordlist.txt
```

### Generate hashes
```bash
python3 hash_cracker.py --generate -t "password"        # all algorithms
python3 hash_cracker.py --generate -t "hello" --algo md5 # specific algo
```

### Identify hash type
```bash
python3 hash_cracker.py --identify 5f4dcc3b5aa765d61d8327deb882cf99
```

---

## 📋 Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--hash` | Hash to crack | — |
| `--identify` | Identify hash type only | — |
| `--generate` | Generate hash(es) | — |
| `-t`, `--text` | Text to hash | — |
| `-w`, `--wordlist` | Path to wordlist file | built-in |
| `--algo` | Algorithm: md5/sha1/sha256/sha512 | auto |
| `--threads` | Concurrent threads | `50` |
| `--all` | Show all hash types when generating | — |
| `-v`, `--verbose` | Show each word being tested | — |

---

## 📸 Example Output

### Hash Generator
```
  Hash values for: password

  MD5      5f4dcc3b5aa765d61d8327deb882cf99
  SHA1     5baa61e4c9b93f3f0682250b6cf8331b7ee68fd8
  SHA256   5e884898da28047151d0e56f8dc629277...
  SHA512   b109f3bbbc244eb82441917ed06d618b9...

  [*] Note: hashing is one-way — you cannot reverse a hash
  [*] That's why we use wordlists to crack them!
```

### Hash Cracker
```
  Hash Analysis:
  Hash   : 5f4dcc3b5aa765d61d8327deb882cf99
  Length : 32 characters
  Type   : MD5

  [*] Auto-detected: MD5
  [*] Using built-in wordlist (50 common passwords)

  [*] Starting crack — algo=MD5 | threads=50 | words=50

  [████████████████████████████████] 50/50  12,450/s
  ─────────────────────────────────────────────────────

  Results:
  ─────────────────────────────────────
  Hash      : 5f4dcc3b5aa765d61d8327deb882cf99
  Algorithm : MD5
  Attempts  : 50
  Time      : 0.004s
  Speed     : 12,450 hashes/sec
  ─────────────────────────────────────

  [+] CRACKED!
  Plaintext : password
```

---

## 🧠 How It Works

### Why can't we reverse a hash?
Hash functions are **one-way mathematical functions**. Given `hash("password") = 5f4dcc...`, it's computationally infeasible to go from `5f4dcc...` back to `"password"`. This is by design — passwords are stored as hashes so even database admins can't read them.

### Wordlist Attack
Instead of reversing the hash, we:
1. Take each word from the wordlist
2. Hash it with the same algorithm
3. Compare with the target hash
4. Match = plaintext found

```python
for word in wordlist:
    if hashlib.md5(word.encode()).hexdigest() == target_hash:
        return word  # cracked!
```

### Why is MD5 dangerous for passwords?
- A modern GPU can compute **10+ billion MD5 hashes/second**
- The entire rockyou.txt wordlist (14 million passwords) takes **< 1 millisecond**
- Always use **bcrypt**, **scrypt**, or **Argon2** for password storage — they are intentionally slow

### Hash Length Reference

| Algorithm | Output Length | Example |
|-----------|--------------|---------|
| MD5 | 32 hex chars | `5f4dcc3b5aa765d61d8327deb882cf99` |
| SHA1 | 40 hex chars | `5baa61e4c9b93f3f0682250b6cf8331b7ee68fd8` |
| SHA256 | 64 hex chars | `5e884898da28047151d0e56f8dc62927...` |
| SHA512 | 128 hex chars | `b109f3bbbc244eb82441917ed0...` |

---

## 🎯 Recommended Wordlists

| Wordlist | Size | Download |
|----------|------|----------|
| rockyou.txt | 14M passwords | Included in Kali Linux |
| SecLists | Multiple | [github.com/danielmiessler/SecLists](https://github.com/danielmiessler/SecLists) |
| Built-in | 50 passwords | Included in this tool |

---

## 🎯 Recommended Practice Environments

- [CrackStation](https://crackstation.net) — compare your results
- [TryHackMe](https://tryhackme.com) — hash cracking rooms
- [HackTheBox](https://hackthebox.com) — CTF challenges with hash cracking
- Local test: generate a hash with `--generate`, then crack it with `--hash`

---

## ⚠️ Legal Disclaimer

This tool was created strictly for **educational purposes** and **authorized security testing**.  
Only use on hashes you own or have explicit permission to test.  
The authors take no responsibility for any misuse of this software.

---

## 👥 About Xerxes Bytes

**Xerxes Bytes** is a student cybersecurity group exploring offensive and defensive security through hands-on projects. We build open-source tools to learn scripting, penetration testing techniques, and vulnerability research in controlled environments.

🔗 GitHub: [github.com/zopiros](https://github.com/zopiros)

---

## 📄 License

MIT License — free to use, modify, and distribute with attribution.
