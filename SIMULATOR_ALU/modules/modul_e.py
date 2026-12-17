import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation


# ==========================================================
# FORMAT TUGAS: 32-BIT FLOATING POINT
# 1 bit sign | 8 bit exponent (bias 128) | 23 bit fraction
# Bit 1 significand bersifat implisit untuk bilangan normal.
#
# Catatan format:
# - Exponent field 0 dipakai untuk nol (subnormal tidak didukung).
# - Exponent field 255 dicadangkan.
# - Bilangan normal memakai exponent field 1 sampai 254.
# - Pembulatan: round to nearest, ties to even.
# ==========================================================

BIAS = 128
FRACTION_BITS = 23
SIGNIFICAND_BITS = 24
HIDDEN_BIT = 1 << FRACTION_BITS
MAX_EXP_FIELD = 254
MIN_EXP_FIELD = 1
GRS_BITS = 3


def int_to_bits(value, width):
    if value < 0 or value >= (1 << width):
        raise ValueError("Nilai tidak muat pada lebar bit yang diminta.")
    return format(value, f"0{width}b")


def bits_to_int(bits):
    return int(bits, 2)


# ---------- Operasi integer berbasis bit ----------

def add_unsigned_int(a, b):
    result = 0
    carry = 0
    position = 0
    while a or b or carry:
        bit_a = a & 1
        bit_b = b & 1
        sum_bit = bit_a ^ bit_b ^ carry
        carry = (bit_a & bit_b) | (bit_a & carry) | (bit_b & carry)
        result |= sum_bit << position
        a >>= 1
        b >>= 1
        position += 1
    return result


def subtract_unsigned_int(a, b):
    if a < b:
        raise ValueError("Pengurangan internal membutuhkan A >= B.")
    result = 0
    borrow = 0
    position = 0
    while a or b or borrow:
        bit_a = a & 1
        bit_b = b & 1
        difference = bit_a ^ bit_b ^ borrow
        next_borrow = ((1 - bit_a) & (bit_b | borrow)) | (bit_b & borrow)
        result |= difference << position
        borrow = next_borrow
        a >>= 1
        b >>= 1
        position += 1
    return result


def multiply_unsigned_int(a, b):
    result = 0
    multiplicand = a
    multiplier = b
    while multiplier:
        if multiplier & 1:
            result = add_unsigned_int(result, multiplicand)
        multiplicand <<= 1
        multiplier >>= 1
    return result


def divide_unsigned_int(dividend, divisor):
    if divisor == 0:
        raise ZeroDivisionError("Pembagian dengan nol tidak diperbolehkan.")
    quotient = 0
    remainder = 0
    for position in range(dividend.bit_length() - 1, -1, -1):
        remainder = (remainder << 1) | ((dividend >> position) & 1)
        if remainder >= divisor:
            remainder = subtract_unsigned_int(remainder, divisor)
            quotient |= 1 << position
    return quotient, remainder


def shift_right_jam(value, count):
    """Geser kanan; semua bit yang terbuang diringkas menjadi sticky bit."""
    if count <= 0:
        return value
    if value == 0:
        return 0
    if count >= value.bit_length():
        return 1
    lost_mask = (1 << count) - 1
    sticky = 1 if (value & lost_mask) else 0
    return (value >> count) | sticky


def round_right_even(value, shift):
    """Membulatkan value / 2**shift dengan aturan ties-to-even."""
    if shift <= 0:
        return value << (-shift)
    retained = value >> shift
    remainder = value & ((1 << shift) - 1)
    halfway = 1 << (shift - 1)
    if remainder > halfway or (remainder == halfway and (retained & 1)):
        retained = add_unsigned_int(retained, 1)
    return retained


def round_grs(extended):
    """Input memiliki 3 bit ekstra: guard, round, sticky."""
    retained = extended >> GRS_BITS
    guard = (extended >> 2) & 1
    round_bit = (extended >> 1) & 1
    sticky = extended & 1
    increment = guard and (round_bit or sticky or (retained & 1))
    if increment:
        retained = add_unsigned_int(retained, 1)
    return retained, guard, round_bit, sticky


# ---------- Konversi format ----------

def ratio_exponent(numerator, denominator):
    """Cari e sehingga 1 <= numerator/denominator/2**e < 2."""
    exponent = numerator.bit_length() - denominator.bit_length()

    def less_than_power_two(power):
        if power >= 0:
            return numerator < (denominator << power)
        return (numerator << (-power)) < denominator

    def at_least_power_two(power):
        if power >= 0:
            return numerator >= (denominator << power)
        return (numerator << (-power)) >= denominator

    while less_than_power_two(exponent):
        exponent -= 1
    while at_least_power_two(exponent + 1):
        exponent += 1
    return exponent


def rounded_ratio(numerator, denominator):
    """Pembulatan numerator/denominator ke integer terdekat, ties-to-even."""
    quotient, remainder = divide_unsigned_int(numerator, denominator)
    twice_remainder = remainder << 1
    if twice_remainder > denominator or (
        twice_remainder == denominator and (quotient & 1)
    ):
        quotient = add_unsigned_int(quotient, 1)
    return quotient


def pack_fp(sign, exponent_field, significand):
    if significand == 0:
        return "0" * 32
    if sign not in (0, 1):
        raise ValueError("Bit tanda harus 0 atau 1.")
    if exponent_field < MIN_EXP_FIELD or exponent_field > MAX_EXP_FIELD:
        if exponent_field > MAX_EXP_FIELD:
            raise OverflowError("Exponent overflow: field exponent melebihi 254.")
        raise OverflowError("Exponent underflow: field exponent kurang dari 1.")
    if significand < HIDDEN_BIT or significand >= (1 << SIGNIFICAND_BITS):
        raise ValueError("Significand belum ternormalisasi 24-bit.")
    fraction = significand & (HIDDEN_BIT - 1)
    return str(sign) + int_to_bits(exponent_field, 8) + int_to_bits(fraction, 23)


def unpack_fp(bits):
    if len(bits) != 32 or any(bit not in "01" for bit in bits):
        raise ValueError("Representasi Floating Point harus tepat 32 bit biner.")
    sign = int(bits[0])
    exponent_field = bits_to_int(bits[1:9])
    fraction = bits_to_int(bits[9:])
    if exponent_field == 0:
        if fraction == 0:
            return sign, 0, fraction, 0
        raise ValueError("Exponent 0 dengan fraction bukan nol tidak didukung (subnormal).")
    if exponent_field == 255:
        raise ValueError("Exponent 255 dicadangkan dan tidak digunakan.")
    return sign, exponent_field, fraction, HIDDEN_BIT | fraction


def decimal_to_fp(value):
    """Konversi teks desimal secara rasional, tanpa membulatkan lewat float."""
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValueError("Masukkan bilangan desimal yang valid.")
    if not number.is_finite():
        raise ValueError("Input harus berupa bilangan terbatas.")
    if number.is_zero():
        return "0" * 32, "Nilai nol direpresentasikan dengan seluruh bit 0."

    sign = 1 if number.is_signed() else 0
    numerator, denominator = abs(number).as_integer_ratio()
    exponent = ratio_exponent(numerator, denominator)
    exponent_field = exponent + BIAS

    if exponent_field > MAX_EXP_FIELD:
        raise OverflowError("Exponent overflow saat konversi desimal.")
    if exponent_field < MIN_EXP_FIELD:
        raise OverflowError("Exponent underflow saat konversi desimal.")

    # significand = nilai / 2**exponent * 2**23
    shift = FRACTION_BITS - exponent
    if shift >= 0:
        scaled_num = numerator << shift
        significand = rounded_ratio(scaled_num, denominator)
    else:
        scaled_den = denominator << (-shift)
        significand = rounded_ratio(numerator, scaled_den)

    if significand >= (1 << SIGNIFICAND_BITS):
        significand >>= 1
        exponent_field += 1

    if exponent_field > MAX_EXP_FIELD:
        raise OverflowError("Exponent overflow setelah pembulatan.")
    if exponent_field < MIN_EXP_FIELD:
        raise OverflowError("Exponent underflow setelah pembulatan.")

    return pack_fp(sign, exponent_field, significand), (
        "Konversi selesai dengan pembulatan round-to-nearest, ties-to-even."
    )


def fp_to_decimal(bits):
    sign, exponent_field, _, significand = unpack_fp(bits)
    if significand == 0:
        return 0.0
    exponent = exponent_field - BIAS
    value = significand / HIDDEN_BIT
    value *= 2.0 ** exponent
    return -value if sign else value


# ---------- Normalisasi dan pembulatan hasil operasi ----------

def finish_extended(sign, exponent_field, extended, logs):
    """
    Normalisasi nilai significand yang memiliki 3 bit GRS.
    Bit tersembunyi target berada pada posisi 26.
    """
    if extended == 0:
        logs.append("Hasil significand nol.")
        return "0" * 32

    target = HIDDEN_BIT << GRS_BITS
    upper = target << 1

    while extended >= upper:
        extended = shift_right_jam(extended, 1)
        exponent_field += 1
        logs.append("Normalisasi: geser kanan 1 bit; exponent bertambah 1.")

    while extended < target:
        extended <<= 1
        exponent_field -= 1
        logs.append("Normalisasi: geser kiri 1 bit; exponent berkurang 1.")

    if exponent_field > MAX_EXP_FIELD:
        raise OverflowError("Exponent overflow: hasil melebihi rentang format.")
    if exponent_field < MIN_EXP_FIELD:
        raise OverflowError(
            "Exponent underflow: hasil di bawah bilangan normal terkecil "
            "(subnormal tidak didukung oleh implementasi ini)."
        )

    significand, guard, round_bit, sticky = round_grs(extended)
    logs.append(
        f"Pembulatan GRS: guard={guard}, round={round_bit}, sticky={sticky}."
    )
    logs.append("Aturan pembulatan: round to nearest, ties to even.")

    if significand >= (1 << SIGNIFICAND_BITS):
        significand >>= 1
        exponent_field += 1
        logs.append("Pembulatan menghasilkan carry; significand digeser kanan.")

    if exponent_field > MAX_EXP_FIELD:
        raise OverflowError("Exponent overflow setelah pembulatan.")
    if exponent_field < MIN_EXP_FIELD:
        raise OverflowError("Exponent underflow setelah pembulatan.")

    return pack_fp(sign, exponent_field, significand)


# ---------- Penjumlahan dan pengurangan ----------

def fp_add_sub(bits_a, bits_b, subtract=False):
    sign_a, exp_a, _, sig_a = unpack_fp(bits_a)
    sign_b, exp_b, _, sig_b = unpack_fp(bits_b)
    name = "PENGURANGAN" if subtract else "PENJUMLAHAN"
    logs = [f"OPERASI {name} FLOATING POINT", "", "FASE 1 - CEK NOL"]

    if subtract:
        sign_b ^= 1
        logs.append("Pengurangan dilakukan dengan membalik bit tanda operand B.")

    if sig_a == 0 and sig_b == 0:
        logs.append("Kedua operand nol; hasil = 0.")
        return "0" * 32, logs
    if sig_a == 0:
        logs.append("A nol; hasil mengikuti B setelah penyesuaian tanda.")
        return pack_fp(sign_b, exp_b, sig_b) if sig_b else "0" * 32, logs
    if sig_b == 0:
        logs.append("B nol; hasil mengikuti A.")
        return pack_fp(sign_a, exp_a, sig_a), logs

    logs.append("Kedua operand bukan nol.")
    logs.extend(["", "FASE 2 - ALIGN SIGNIFICAND"])

    # Tambahkan tiga bit GRS sebelum alignment.
    ext_a = sig_a << GRS_BITS
    ext_b = sig_b << GRS_BITS

    if exp_a > exp_b:
        difference = exp_a - exp_b
        ext_b = shift_right_jam(ext_b, difference)
        result_exp = exp_a
        logs.append(f"Exponent B lebih kecil {difference}; B digeser kanan dengan sticky.")
    elif exp_b > exp_a:
        difference = exp_b - exp_a
        ext_a = shift_right_jam(ext_a, difference)
        result_exp = exp_b
        logs.append(f"Exponent A lebih kecil {difference}; A digeser kanan dengan sticky.")
    else:
        result_exp = exp_a
        logs.append("Exponent sama; alignment tidak diperlukan.")

    logs.extend(["", "FASE 3 - TAMBAH/KURANG SIGNIFICAND"])
    if sign_a == sign_b:
        extended_result = add_unsigned_int(ext_a, ext_b)
        result_sign = sign_a
        logs.append("Tanda sama: significand dijumlahkan.")
    elif ext_a >= ext_b:
        extended_result = subtract_unsigned_int(ext_a, ext_b)
        result_sign = sign_a
        logs.append("Tanda berbeda: significand A dikurangi B.")
    else:
        extended_result = subtract_unsigned_int(ext_b, ext_a)
        result_sign = sign_b
        logs.append("Tanda berbeda: significand B dikurangi A.")

    logs.extend(["", "FASE 4 - NORMALISASI DAN PEMBULATAN"])
    result_bits = finish_extended(result_sign, result_exp, extended_result, logs)
    return result_bits, logs


# ---------- Perkalian ----------

def fp_multiply(bits_a, bits_b):
    sign_a, exp_a, _, sig_a = unpack_fp(bits_a)
    sign_b, exp_b, _, sig_b = unpack_fp(bits_b)
    logs = ["OPERASI PERKALIAN FLOATING POINT"]

    if sig_a == 0 or sig_b == 0:
        logs.append("Salah satu operand nol; hasil perkalian = 0.")
        return "0" * 32, logs

    result_sign = sign_a ^ sign_b
    logs.append(f"Bit tanda: {sign_a} XOR {sign_b} = {result_sign}.")

    # Koreksi bias: EA + EB - bias.
    result_exp = exp_a + exp_b - BIAS
    logs.append(f"Exponent awal = {exp_a} + {exp_b} - {BIAS} = {result_exp}.")

    logs.append("Significand dikalikan dengan shift-and-add.")
    product = multiply_unsigned_int(sig_a, sig_b)

    # Produk berada pada [2^46, 2^48). Pilih skala sesuai bit normalisasi.
    if product >= (1 << 47):
        result_exp += 1
        extended = product >> (FRACTION_BITS - GRS_BITS + 1)
        logs.append("Produk >= 2; geser skala 1 bit dan exponent bertambah.")
    else:
        extended = product >> (FRACTION_BITS - GRS_BITS)
        logs.append("Produk < 2; skala significand dipertahankan.")

    # Bit-bit produk yang dibuang dirangkum ke sticky.
    shift = (FRACTION_BITS - GRS_BITS + 1) if product >= (1 << 47) else (FRACTION_BITS - GRS_BITS)
    lost_mask = (1 << shift) - 1
    if product & lost_mask:
        extended |= 1

    logs.append("Normalisasi akhir dan pembulatan GRS dilakukan.")
    result_bits = finish_extended(result_sign, result_exp, extended, logs)
    return result_bits, logs


# ---------- Pembagian ----------

def fp_divide(bits_a, bits_b):
    sign_a, exp_a, _, sig_a = unpack_fp(bits_a)
    sign_b, exp_b, _, sig_b = unpack_fp(bits_b)
    logs = ["OPERASI PEMBAGIAN FLOATING POINT"]

    if sig_b == 0:
        raise ZeroDivisionError("Pembagian dengan nol tidak diperbolehkan.")
    if sig_a == 0:
        logs.append("Dividend nol; hasil pembagian = 0.")
        return "0" * 32, logs

    result_sign = sign_a ^ sign_b
    logs.append(f"Bit tanda: {sign_a} XOR {sign_b} = {result_sign}.")
    result_exp = exp_a - exp_b + BIAS
    logs.append(f"Exponent awal = {exp_a} - {exp_b} + {BIAS} = {result_exp}.")

    # Hasil quotient dihitung dengan 3 bit GRS tambahan.
    if sig_a >= sig_b:
        numerator = sig_a << (FRACTION_BITS + GRS_BITS)
        logs.append("Rasio significand >= 1; exponent tidak dikurangi.")
    else:
        numerator = sig_a << (FRACTION_BITS + GRS_BITS + 1)
        result_exp -= 1
        logs.append("Rasio significand < 1; geser skala dan kurangi exponent 1.")

    quotient, remainder = divide_unsigned_int(numerator, sig_b)
    if remainder:
        quotient |= 1  # sticky bit
    logs.append(f"Pembagian biner selesai; remainder internal = {remainder}.")
    logs.append("Normalisasi akhir dan pembulatan GRS dilakukan.")

    result_bits = finish_extended(result_sign, result_exp, quotient, logs)
    return result_bits, logs


# ==========================================================
# TAMPILAN MODUL E
# ==========================================================

def buka_modul_e(parent):
    window = tk.Toplevel(parent)
    window.title("MODUL E | Floating Point 32-bit")
    window.geometry("1100x780")
    window.minsize(850, 600)
    window.configure(bg="#0f172a")

    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "TCombobox",
        fieldbackground="white",
        background="white",
        foreground="#111827",
        arrowcolor="#111827",
        padding=4
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", "white")],
        foreground=[("readonly", "#111827")]
    )

    header = tk.Frame(window, bg="#111827")
    header.pack(fill="x")
    tk.Label(
        header, text="MODUL E - FLOATING POINT 32-BIT",
        font=("Arial", 23, "bold"), fg="#38bdf8", bg="#111827"
    ).pack(pady=(15, 5))
    tk.Label(
        header, text="BINARY FLOATING POINT ARITHMETIC | BIAS 128",
        font=("Arial", 11), fg="white", bg="#111827"
    ).pack(pady=(0, 15))

    input_frame = tk.LabelFrame(
        window, text="INPUT PERHITUNGAN", font=("Arial", 11, "bold"),
        bg="#1e293b", fg="white", padx=15, pady=12
    )
    input_frame.pack(fill="x", padx=20, pady=12)

    tk.Label(input_frame, text="Operasi:", bg="#1e293b", fg="white").grid(
        row=0, column=0, padx=8, pady=8, sticky="w"
    )
    operation_var = tk.StringVar(value="Penjumlahan")
    ttk.Combobox(
        input_frame, textvariable=operation_var,
        values=["Konversi", "Penjumlahan", "Pengurangan", "Perkalian", "Pembagian"],
        state="readonly", width=20
    ).grid(row=0, column=1, padx=8, sticky="w")

    tk.Label(input_frame, text="Bilangan A:", bg="#1e293b", fg="white").grid(
        row=1, column=0, padx=8, pady=8, sticky="w"
    )
    entry_a = tk.Entry(input_frame, width=24, font=("Arial", 11))
    entry_a.grid(row=1, column=1, padx=8, sticky="w")

    tk.Label(input_frame, text="Bilangan B:", bg="#1e293b", fg="white").grid(
        row=1, column=2, padx=8, pady=8, sticky="w"
    )
    entry_b = tk.Entry(input_frame, width=24, font=("Arial", 11))
    entry_b.grid(row=1, column=3, padx=8, sticky="w")

    tk.Label(
        input_frame,
        text="Masukkan bilangan desimal. Operasi Konversi hanya memproses A.",
        bg="#1e293b", fg="#cbd5e1", font=("Arial", 9)
    ).grid(row=2, column=0, columnspan=4, padx=8, pady=(5, 0), sticky="w")

    result_frame = tk.LabelFrame(
        window, text="HASIL SIMULASI", font=("Arial", 11, "bold"),
        bg="#1e293b", fg="white", padx=10, pady=10
    )
    result_frame.pack(fill="both", expand=True, padx=20, pady=8)

    output = tk.Text(
        result_frame, bg="#020617", fg="#38bdf8",
        insertbackground="white", font=("Consolas", 10),
        wrap="none", relief="flat", padx=10, pady=10
    )
    output.pack(fill="both", expand=True)

    def tampilkan_format(label, bits):
        _, exponent, _, significand = unpack_fp(bits)
        output.insert(tk.END, f"{label} 32-bit : {bits}\n")
        if significand == 0:
            output.insert(tk.END, "  Nilai      : 0\n")
            return
        output.insert(
            tk.END,
            f"  Sign       : {bits[0]}\n"
            f"  Exponent   : {bits[1:9]} (field {exponent}, bias {BIAS})\n"
            f"  Fraction   : {bits[9:]}\n"
            f"  Significand: 1.{bits[9:]} (bit 1 implisit)\n"
        )

    def proses():
        output.delete("1.0", tk.END)
        try:
            operation = operation_var.get()
            raw_a = entry_a.get().strip()
            if not raw_a:
                raise ValueError("Bilangan A wajib diisi.")
            bits_a, note_a = decimal_to_fp(raw_a)
            value_a = Decimal(raw_a)

            output.insert(tk.END, "SIMULASI ALU - MODUL E\n")
            output.insert(tk.END, "=" * 78 + "\n\n")
            output.insert(tk.END, "FORMAT: 1 SIGN | 8 EXPONENT | 23 FRACTION\n")
            output.insert(tk.END, f"BIAS EXPONENT: {BIAS}\n\n")
            output.insert(tk.END, "KONVERSI OPERAND A\n" + "-" * 78 + "\n")
            output.insert(tk.END, f"A Desimal : {value_a}\n")
            tampilkan_format("A", bits_a)
            output.insert(tk.END, f"Catatan   : {note_a}\n\n")

            if operation == "Konversi":
                output.insert(tk.END, f"A kembali ke desimal: {fp_to_decimal(bits_a)}\n")
                output.see(tk.END)
                return

            raw_b = entry_b.get().strip()
            if not raw_b:
                raise ValueError("Bilangan B wajib diisi.")
            bits_b, note_b = decimal_to_fp(raw_b)
            value_b = Decimal(raw_b)

            output.insert(tk.END, "KONVERSI OPERAND B\n" + "-" * 78 + "\n")
            output.insert(tk.END, f"B Desimal : {value_b}\n")
            tampilkan_format("B", bits_b)
            output.insert(tk.END, f"Catatan   : {note_b}\n\n")

            if operation == "Penjumlahan":
                result_bits, logs = fp_add_sub(bits_a, bits_b, False)
            elif operation == "Pengurangan":
                result_bits, logs = fp_add_sub(bits_a, bits_b, True)
            elif operation == "Perkalian":
                result_bits, logs = fp_multiply(bits_a, bits_b)
            else:
                result_bits, logs = fp_divide(bits_a, bits_b)

            output.insert(tk.END, "LANGKAH ALGORITMA\n" + "-" * 78 + "\n")
            for line in logs:
                output.insert(tk.END, line + "\n")

            output.insert(tk.END, "\nHASIL AKHIR\n" + "=" * 78 + "\n")
            output.insert(tk.END, f"Operasi       : {operation}\n")
            tampilkan_format("Hasil", result_bits)
            output.insert(tk.END, f"Hasil Desimal : {fp_to_decimal(result_bits)}\n")
            output.see(tk.END)

        except (ValueError, OverflowError, ZeroDivisionError) as error:
            messagebox.showerror(
                "Perhitungan Tidak Dapat Dilakukan", str(error), parent=window
            )

    def bersihkan():
        entry_a.delete(0, tk.END)
        entry_b.delete(0, tk.END)
        output.delete("1.0", tk.END)
        operation_var.set("Penjumlahan")
        entry_a.focus()

    button_frame = tk.Frame(window, bg="#0f172a")
    button_frame.pack(side="bottom", fill="x", pady=12, before=result_frame)

    tk.Button(
        button_frame, text="PROSES PERHITUNGAN", command=proses,
        font=("Arial", 11, "bold"), bg="#2563eb", fg="white",
        activebackground="#1d4ed8", activeforeground="white",
        width=22, height=2, relief="flat", cursor="hand2"
    ).pack(side="left", padx=(20, 8))

    tk.Button(
        button_frame, text="BERSIHKAN", command=bersihkan,
        font=("Arial", 11, "bold"), bg="#475569", fg="white",
        activebackground="#334155", activeforeground="white",
        width=15, height=2, relief="flat", cursor="hand2"
    ).pack(side="left", padx=8)
