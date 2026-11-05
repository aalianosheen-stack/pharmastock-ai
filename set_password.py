"""
PharmaStock AI - create the password code for the online app.

Plain-English: you type a password; this turns it into a scrambled code
(a "hash"). Only the code goes online - your real password is never saved.
Stars (*) appear as you type so you can see it is working.
The finished code line is copied to your clipboard automatically.
"""
import base64
import hashlib
import os
import subprocess
import sys


def hash_password(password: str, iterations: int = 310_000) -> str:
    """Same method as app.py: salted PBKDF2-SHA256."""
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return "pbkdf2_sha256${}${}${}".format(
        iterations, base64.b64encode(salt).decode(), base64.b64encode(digest).decode())


def ask(prompt: str) -> str:
    """Read a password showing * for each key (Windows); falls back to hidden input."""
    try:
        import msvcrt
    except ImportError:
        import getpass
        return getpass.getpass(prompt)
    print(prompt, end="", flush=True)
    chars = []
    while True:
        ch = msvcrt.getwch()
        if ch in ("\r", "\n"):
            print()
            return "".join(chars)
        if ch == "\x03":
            raise KeyboardInterrupt
        if ch == "\b":
            if chars:
                chars.pop()
                print("\b \b", end="", flush=True)
        elif ch in ("\x00", "\xe0"):
            msvcrt.getwch()  # ignore arrow / function keys
        else:
            chars.append(ch)
            print("*", end="", flush=True)


def main() -> None:
    print("\n=== PharmaStock AI - set your online password ===")
    print("Use 12 or more characters, e.g.  Rajanpur-Store-2027")
    print("A * appears for every key you press.\n")
    while True:
        p1 = ask("Type new password, then press Enter: ")
        if len(p1) < 12:
            print(f"  That was {len(p1)} characters - please use 12 or more.\n")
            continue
        if p1 != ask("Type it again, then press Enter:    "):
            print("  The two did not match - let's try again.\n")
            continue
        break

    line = f'APP_PASSWORD_HASH = "{hash_password(p1)}"'
    copied = False
    if sys.platform == "win32":
        try:
            subprocess.run("clip", input=line.encode("utf-16-le"), check=True, shell=True)
            copied = True
        except Exception:
            pass
    print("\nDONE. Your password code is:\n")
    print(line + "\n")
    print("It has been COPIED to your clipboard." if copied else "Copy the line above.")
    print("Paste it in Streamlit Cloud > your app > Settings > Secrets.")
    print("Remember your password - it cannot be recovered, only replaced by running this again.\n")


if __name__ == "__main__":
    main()
