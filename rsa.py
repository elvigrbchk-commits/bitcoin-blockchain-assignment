import random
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

def is_prime(number, rounds=40):
    if number < 2:
        return False

    small_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]

    for prime in small_primes:
        if number == prime:
            return True

        if number % prime == 0:
            return False

    d = number - 1
    s = 0

    while d % 2 == 0:
        d //= 2
        s += 1

    for _ in range(rounds):
        a = random.randrange(2, number - 1)
        x = modular_exponentiation(a, d, number)

        if x == 1 or x == number - 1:
            continue

        for _ in range(s - 1):
            x = (x * x) % number

            if x == number - 1:
                break
        else:
            return False

    return True

def generate_prime(bits):
    if bits < 2:
        raise ValueError("Bit length must be at least 2")

    while True:
        candidate = random.getrandbits(bits)

        candidate |= (1 << (bits - 1))
        candidate |= 1

        if is_prime(candidate):
            return candidate

def generate_keys(bits=512):
    if bits < 512:
        raise ValueError("RSA key size must be at least 512 bits")

    while True:
        p = generate_prime(bits // 2)
        q = generate_prime(bits - bits // 2)

        if p == q:
            continue

        n = p * q

        if n.bit_length() < bits:
            continue

        phi = (p - 1) * (q - 1)
        e = 65537

        if gcd(e, phi) != 1:
            continue

        d = modular_inverse(e, phi)

        public_key = (e, n)
        private_key = (d, n)

        return public_key, private_key

def encrypt(message, public_key):
    e, n = public_key

    if not isinstance(message, int) or isinstance(message, bool):
        raise TypeError("Message must be an integer")

    if not 0 <= message < n:
        raise ValueError("Message must be between 0 and n - 1")

    return modular_exponentiation(message, e, n)


def decrypt(ciphertext, private_key):
    d, n = private_key

    if not isinstance(ciphertext, int) or isinstance(ciphertext, bool):
        raise TypeError("Ciphertext must be an integer")

    if not 0 <= ciphertext < n:
        raise ValueError("Ciphertext must be between 0 and n - 1")

    return modular_exponentiation(ciphertext, d, n)
