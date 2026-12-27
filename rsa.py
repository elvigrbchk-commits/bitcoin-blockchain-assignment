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
