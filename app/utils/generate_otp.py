import secrets
import string

def generate_otp(length=6):
    characters = string.digits
    otp = ''.join(secrets.choice(characters) for _ in range(length))
    return otp