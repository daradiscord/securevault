# SecureVault 🔐

AES-GCM şifreleme ile korunan, CLI tabanlı bir password generator & manager.

## Özellikler

- **Şifre Üretici** — Uzunluk, karakter seti kontrolü, entropy hesaplama
- **Şifreli Kasa** — Tüm şifreler AES-256-GCM ile şifrelenir (PBKDF2 key derivation)
- **CLI Arayüz** — Hızlı, script edilebilir, minimal bağımlılık
- **Pano Desteği** — pyperclip ile otomatik kopyalama

## Kurulum

```bash
pip install -r requirements.txt
```

## Kullanım

```bash
# Kasa oluştur (ilk çalıştırmada)
python main.py --init

# Şifre üret (varsayılan 16 karakter, tüm setler)
python main.py --generate
python main.py --generate --length 24 --no-symbols

# Şifre ekle
python main.py --add github kullanici_adi

# Şifre getir
python main.py --get github
python main.py --get github kullanici_adi

# Tüm kayıtları listele
python main.py --list

# Kayıt sil
python main.py --delete github
```

## Güvenlik

- Master şifre asla diske yazılmaz
- PBKDF2-HMAC-SHA256 (600.000 iterasyon) ile key derivation
- AES-256-GCM ile authenticated encryption
- Her kayıt için unique nonce (IV)
- SQLite veritabanı `.gitignore` ile korunur
