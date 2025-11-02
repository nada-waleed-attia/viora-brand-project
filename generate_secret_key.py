"""
Generate a secure SECRET_KEY for Flask
"""
import secrets

# Generate a secure random key
secret_key = secrets.token_hex(32)

print("\n" + "="*80)
print("🔐 SECRET KEY للإنتاج")
print("="*80)
print("\nانسخ هذا المفتاح واستخدمه في Environment Variables:\n")
print(f"SECRET_KEY={secret_key}")
print("\n" + "="*80)
print("\n⚠️ مهم: لا تشارك هذا المفتاح مع أحد!")
print("⚠️ استخدمه في PythonAnywhere أو أي منصة نشر\n")
