import os
import json
import sqlite3
from base64 import urlsafe_b64encode, urlsafe_b64decode

from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes


DB_PATH = os.path.join(os.path.dirname(__file__), "vault.db")
SALT_FILE = os.path.join(os.path.dirname(__file__), ".salt")


def _derive_key(master_password, salt):
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600000)
    return kdf.derive(master_password.encode())


def _get_salt():
    if os.path.exists(SALT_FILE):
        with open(SALT_FILE, "rb") as f:
            return f.read()
    salt = os.urandom(16)
    with open(SALT_FILE, "wb") as f:
        f.write(salt)
    return salt


def _get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            site TEXT NOT NULL,
            username TEXT NOT NULL,
            encrypted_data TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_site_username ON entries(site, username)
    """)
    conn.commit()
    return conn


def _encrypt(key, plaintext):
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)
    return urlsafe_b64encode(nonce + ciphertext).decode()


def _decrypt(key, encrypted):
    data = urlsafe_b64decode(encrypted.encode())
    nonce = data[:12]
    ciphertext = data[12:]
    aesgcm = AESGCM(key)
    return aesgcm.decrypt(nonce, ciphertext, None).decode()


def init_vault(master_password):
    salt = _get_salt()
    key = _derive_key(master_password, salt)
    conn = _get_connection()
    conn.close()
    return key


def verify_master_password(master_password):
    if not os.path.exists(SALT_FILE):
        return None
    salt = _get_salt()
    key = _derive_key(master_password, salt)
    conn = _get_connection()
    try:
        conn.execute("SELECT COUNT(*) FROM entries")
        conn.close()
        return key
    except Exception:
        conn.close()
        return None


def add_entry(key, site, username, password):
    data = json.dumps({"password": password})
    encrypted = _encrypt(key, data)
    conn = _get_connection()
    try:
        conn.execute(
            "INSERT INTO entries (site, username, encrypted_data) VALUES (?, ?, ?)",
            (site.lower().strip(), username.strip(), encrypted),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_entry(key, site, username=None):
    conn = _get_connection()
    if username:
        rows = conn.execute(
            "SELECT site, username, encrypted_data FROM entries WHERE site = ? AND username = ?",
            (site.lower().strip(), username.strip()),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT site, username, encrypted_data FROM entries WHERE site = ?",
            (site.lower().strip(),),
        ).fetchall()
    conn.close()

    results = []
    for row in rows:
        try:
            data = json.loads(_decrypt(key, row[2]))
            results.append({"site": row[0], "username": row[1], "password": data["password"]})
        except Exception:
            results.append({"site": row[0], "username": row[1], "password": "[çözülemedi]"})
    return results


def list_entries(key):
    conn = _get_connection()
    rows = conn.execute("SELECT site, username FROM entries ORDER BY site").fetchall()
    conn.close()
    return rows


def delete_entry(key, site, username=None):
    conn = _get_connection()
    if username:
        conn.execute(
            "DELETE FROM entries WHERE site = ? AND username = ?",
            (site.lower().strip(), username.strip()),
        )
    else:
        conn.execute(
            "DELETE FROM entries WHERE site = ?",
            (site.lower().strip(),),
        )
    conn.commit()
    deleted = conn.total_changes > 0
    conn.close()
    return deleted
