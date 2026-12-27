def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def modular_inverse(e, phi):
    old_r, r = e, phi
    old_s, s = 1, 0

    while r:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s

    if old_r != 1:
        raise ValueError("Modular inverse does not exist")

    return old_s % phi

def modular_exponentiation(base, exponent, modulus):
    if modulus <= 0:
        raise ValueError("Modulus must be positive")

    if exponent < 0:
        raise ValueError("Exponent must be non-negative")

    result = 1
    base %= modulus

    while exponent > 0:
        if exponent % 2 == 1:
            result = (result * base) % modulus

        base = (base * base) % modulus
        exponent //= 2

    return result
