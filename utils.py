import re, random, string

CODE_REGEX = re.compile(r"^[A-Za-z0-9]{6,8}$")

def validate_code(code: str) -> bool:
    return bool(CODE_REGEX.match(code))

def generate_code(length: int = 6) -> str:
    alphabet = string.ascii_letters + string.digits
    return ''.join(random.choices(alphabet, k=length))