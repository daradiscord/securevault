import sys
import getpass


def get_master_password(prompt="Master şifre: "):
    return getpass.getpass(prompt)


def confirm_master_password():
    p1 = get_master_password("Yeni master şifre: ")
    p2 = get_master_password("Tekrar: ")
    if p1 != p2:
        print("Şifreler eşleşmiyor.")
        return None
    if len(p1) < 4:
        print("Master şifre en az 4 karakter olmalıdır.")
        return None
    return p1


def copy_to_clipboard(text):
    try:
        import pyperclip
        pyperclip.copy(text)
        print("Panoya kopyalandı!")
    except ImportError:
        print("pyperclip yüklü değil. Kopyalama için: pip install pyperclip")
