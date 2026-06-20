import secrets
import string


def generate(length=16, use_upper=True, use_lower=True, use_digits=True, use_symbols=True):
    if not any([use_upper, use_lower, use_digits, use_symbols]):
        raise ValueError("En az bir karakter seti seçilmelidir.")

    chars = ""
    if use_upper:
        chars += string.ascii_uppercase
    if use_lower:
        chars += string.ascii_lowercase
    if use_digits:
        chars += string.digits
    if use_symbols:
        chars += string.punctuation

    if length < 4:
        length = 4

    password = []
    if use_upper:
        password.append(secrets.choice(string.ascii_uppercase))
    if use_lower:
        password.append(secrets.choice(string.ascii_lowercase))
    if use_digits:
        password.append(secrets.choice(string.digits))
    if use_symbols:
        password.append(secrets.choice(string.punctuation))

    for _ in range(length - len(password)):
        password.append(secrets.choice(chars))

    secrets.SystemRandom().shuffle(password)
    return "".join(password)


def estimate_strength(password):
    length = len(password)
    charset_size = 0
    if any(c in string.ascii_lowercase for c in password):
        charset_size += 26
    if any(c in string.ascii_uppercase for c in password):
        charset_size += 26
    if any(c in string.digits for c in password):
        charset_size += 10
    if any(c in string.punctuation for c in password):
        charset_size += 32

    if charset_size == 0:
        return "Bilinmiyor"

    entropy = length * (charset_size.bit_length())
    if entropy < 40:
        return "Zayıf"
    elif entropy < 60:
        return "Orta"
    elif entropy < 80:
        return "Güçlü"
    else:
        return "Çok Güçlü"
