def get_sign(bits):
    # İşaret bitini alır
    return bits[0]


def get_exponent(bits):
    # Üs değerini çözer ve Excess-4 bias'ını çıkarır
    exponent = bits[1:4]
    int_exponent = int(exponent, 2) - 4
    return int_exponent


def get_mantissa(bits):
    # Mantissa bitlerini ayırır
    return bits[4:8]


def is_zero(bits):
    # sıfır bit dizisini kontrol eder
    return bits == "00000000"


def decode_fields(bits):
    # 8 bitlik sayıyı işaret, üs ve mantissa alanlarına ayırır
    if is_zero(bits):
        return "0", 0, "0000"

    sign = get_sign(bits)
    exponent = get_exponent(bits)
    mantissa = get_mantissa(bits)
    return sign, exponent, mantissa


def encode_fields(sign, exponent, mantissa):
    # İşaret, üs ve mantissa parçalarını 8 bitlik metinde birleştirir
    encoded_exponent = exponent + 4
    encoded_exponent_bits = format(encoded_exponent, "03b")
    return sign + encoded_exponent_bits + mantissa



def add_float8(a, b):
    # İki 8 bitlik floating-point sayının toplamını hesaplar
    if is_zero(a):
        return "00000000" if is_zero(b) else b
    if is_zero(b):
        return a

    sign_a, exponent_a, mantissa_a = decode_fields(a)
    sign_b, exponent_b, mantissa_b = decode_fields(b)

    mantissa_a = int(mantissa_a, 2)
    mantissa_b = int(mantissa_b, 2)

    # İki sayıyı toplayabilmek için büyük olan üs değerini ortak üs olarak seçiyoruz.
    max_exp = max(exponent_a, exponent_b)
    shift_a = max_exp - exponent_a
    shift_b = max_exp - exponent_b

    # Mantissaları üs farkına göre sağa kaydırma
    mantissa_a = mantissa_a >> shift_a
    mantissa_b = mantissa_b >> shift_b

    # Sayıların işaretleri aynıysa mantissaları topluyoruz, farklıysa çıkarıyoruz.
    if sign_a == sign_b:
        mantissa_sum = mantissa_a + mantissa_b
        sign = sign_a
    else:
        if mantissa_a == mantissa_b:
            return "00000000"
        mantissa_sum = abs(mantissa_a - mantissa_b)
        sign = sign_a if mantissa_a > mantissa_b else sign_b

    # Sonucun sıfır olup olmadığını kontrol etme
    if mantissa_sum == 0:
        return "00000000"

    # Mantissayı 4 bitlik ikilik metne çevirme
    mantissa_bits = format(mantissa_sum, "04b")

    # Normalizasyon: mantissa 4 bitten uzunsa sağa kaydırıp üssü artırma
    while len(mantissa_bits) > 4:
        mantissa_sum = mantissa_sum >> 1
        mantissa_bits = format(mantissa_sum, "04b")
        max_exp += 1

    # Normalizasyon: mantissayı ilk biti 1 olana kadar sola kaydırıp üssü azaltma
    while not mantissa_bits.startswith("1") and mantissa_sum != 0:
        mantissa_sum = (mantissa_sum << 1) & 0b1111
        mantissa_bits = format(mantissa_sum, "04b")
        max_exp -= 1

    # Underflow kontrolü (alt üs sınırı)
    if max_exp < -4:
        return "00000000"

    # Overflow kontrolü (üst üs sınırı)
    if max_exp > 3:
        raise OverflowError(f"Float8 exponent overflow: max_exp={max_exp} (> 3)")

    return encode_fields(sign, max_exp, mantissa_bits)

def float8_to_decimal(bits):
    if is_zero(bits):
        return 0.0

    sign, exponent, mantissa = decode_fields(bits)

    mantissa_value = int(mantissa, 2)
    actual_exponent = exponent

    magnitude = (mantissa_value / 16.0) * (2 ** actual_exponent)
    value = -magnitude if sign == "1" else magnitude

    return value

