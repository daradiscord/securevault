import sys
import os

from generator import generate, estimate_strength
from vault import (
    init_vault, verify_master_password, add_entry,
    get_entry, list_entries, delete_entry
)
from utils import get_master_password, confirm_master_password, copy_to_clipboard


def cmd_init():
    password = confirm_master_password()
    if not password:
        return
    key = init_vault(password)
    print("Kasa oluşturuldu. Artık şifre ekleyebilirsiniz.")


def cmd_generate():
    length = 16
    use_upper = True
    use_lower = True
    use_digits = True
    use_symbols = True

    args = iter(sys.argv[2:])
    for arg in args:
        if arg == "--length":
            try:
                length = int(next(args))
            except (StopIteration, ValueError):
                pass
        elif arg == "--no-upper":
            use_upper = False
        elif arg == "--no-lower":
            use_lower = False
        elif arg == "--no-digits":
            use_digits = False
        elif arg == "--no-symbols":
            use_symbols = False

    password = generate(length, use_upper, use_lower, use_digits, use_symbols)
    strength = estimate_strength(password)
    print(f"Şifre: {password}")
    print(f"Güç:   {strength}")
    copy_to_clipboard(password)


def _unlock():
    password = get_master_password()
    key = verify_master_password(password)
    if key is None:
        print("Hatalı master şifre.")
        return None
    return key


def cmd_add():
    key = _unlock()
    if not key:
        return

    if len(sys.argv) < 4:
        print("Kullanım: python main.py --add <site> <kullanıcı>")
        return

    site = sys.argv[2]
    username = sys.argv[3]

    generated = generate()
    print(f"Oluşturulan şifre: {generated}")

    choice = input("Bu şifreyi kullan (E/h) veya kendi şifreni gir: ").strip()
    if choice and choice.lower() == "h":
        password = input("Şifre: ")
    else:
        password = generated

    if add_entry(key, site, username, password):
        print(f"'{site}' için kayıt eklendi.")
        copy_to_clipboard(password)
    else:
        print("Bu site/kullanıcı zaten kayıtlı.")


def cmd_get():
    key = _unlock()
    if not key:
        return

    if len(sys.argv) < 3:
        print("Kullanım: python main.py --get <site> [kullanıcı]")
        return

    site = sys.argv[2]
    username = sys.argv[3] if len(sys.argv) > 3 else None

    results = get_entry(key, site, username)
    if not results:
        print("Kayıt bulunamadı.")
        return

    for r in results:
        print(f"Site:     {r['site']}")
        print(f"Kullanıcı: {r['username']}")
        print(f"Şifre:    {r['password']}")
        print("-" * 30)
        copy_to_clipboard(r['password'])


def cmd_list():
    key = _unlock()
    if not key:
        return

    rows = list_entries(key)
    if not rows:
        print("Kasa boş.")
        return

    print(f"{'Site':<30} {'Kullanıcı':<20}")
    print("-" * 50)
    for site, username in rows:
        print(f"{site:<30} {username:<20}")


def cmd_delete():
    key = _unlock()
    if not key:
        return

    if len(sys.argv) < 3:
        print("Kullanım: python main.py --delete <site> [kullanıcı]")
        return

    site = sys.argv[2]
    username = sys.argv[3] if len(sys.argv) > 3 else None

    if delete_entry(key, site, username):
        print("Kayıt silindi.")
    else:
        print("Kayıt bulunamadı.")


def main():
    if len(sys.argv) < 2:
        print("SecureVault - Password Manager")
        print()
        print("Kullanım:")
        print("  python main.py --init                    # Kasa oluştur")
        print("  python main.py --generate [options]      # Şifre üret")
        print("  python main.py --add <site> <kullanıcı>   # Şifre ekle")
        print("  python main.py --get <site> [kullanıcı]   # Şifre getir")
        print("  python main.py --list                    # Tüm kayıtlar")
        print("  python main.py --delete <site> [kullanıcı]# Kayıt sil")
        print()
        print("Generate options: --length N, --no-upper, --no-lower, --no-digits, --no-symbols")
        return

    cmd = sys.argv[1]
    commands = {
        "--init": cmd_init,
        "--generate": cmd_generate,
        "--add": cmd_add,
        "--get": cmd_get,
        "--list": cmd_list,
        "--delete": cmd_delete,
    }

    handler = commands.get(cmd)
    if handler:
        handler()
    else:
        print(f"Bilinmeyen komut: {cmd}")
        print("Kullanılabilir: --init, --generate, --add, --get, --list, --delete")


if __name__ == "__main__":
    main()
