


def _check_t(t):
    if t <= 0:
        raise ValueError("t must be greater than 0")


def _check_a(a):
    if not (0 < a < 1):
        raise ValueError("a must be between 0 and 1")


def kostiakov(k, a, t):
    _check_t(t)
    _check_a(a)
    I = k * t ** a
    i = a * k * t ** (a - 1)
    return I, i


def philip(S, K, t):
    _check_t(t)
    I = S * t ** 0.5 + K * t
    i = 0.5 * S * t ** -0.5 + K
    return I, i


def scs(k, a, c, t):
    _check_t(t)
    _check_a(a)
    I = k * t ** a + c
    i = a * k * t ** (a - 1)  # derivative of I; the constant c drops out
    return I, i
