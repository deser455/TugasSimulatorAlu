
import tkinter as tk
from tkinter import ttk, messagebox


# ==========================================
# KONVERSI BILANGAN
# ==========================================

def decimal_to_binary(value, n):
    return format(value & ((1 << n) - 1), f"0{n}b")


def binary_to_unsigned(bits):
    return int(bits, 2)


def binary_to_signed(bits):
    value = int(bits, 2)

    if bits[0] == "1":
        value -= (1 << len(bits))

    return value


def parse_input(value, n, input_type, signed):
    value = value.strip()

    if not value:
        raise ValueError("Semua input harus diisi.")

    if input_type == "Biner":
        if len(value) != n or any(bit not in "01" for bit in value):
            raise ValueError(
                f"Input biner harus terdiri dari tepat {n} bit."
            )

        if signed:
            return binary_to_signed(value), value

        return binary_to_unsigned(value), value

    number = int(value)

    if signed:
        minimum = -(1 << (n - 1))
        maximum = (1 << (n - 1)) - 1
    else:
        minimum = 0
        maximum = (1 << n) - 1

    if number < minimum or number > maximum:
        raise ValueError(
            f"Nilai harus antara {minimum} sampai {maximum}."
        )

    return number, decimal_to_binary(number, n)


# ==========================================
# PENJUMLAHAN BINER MANUAL
# ==========================================

def add_bits(a, b, initial_carry=0):
    n = len(a)
    result = ["0"] * n
    carry = initial_carry

    for i in range(n - 1, -1, -1):
        x = int(a[i])
        y = int(b[i])

        bit = x ^ y ^ carry

        next_carry = (
            (x & y) |
            (x & carry) |
            (y & carry)
        )

        result[i] = str(bit)
        carry = next_carry

    return "".join(result)


# ==========================================
# PENGURANGAN BINER MANUAL
# ==========================================

def subtract_bits(a, b):
    inverted_b = "".join(
        "1" if bit == "0" else "0"
        for bit in b
    )

    return add_bits(a, inverted_b, 1)


# ==========================================
# NEGASI KOMPLEMEN DUA
# ==========================================

def negate_bits(bits):
    inverted = "".join(
        "1" if bit == "0" else "0"
        for bit in bits
    )

    return add_bits(
        inverted,
        "0" * (len(bits) - 1) + "1"
    )


# ==========================================
# UNSIGNED RESTORING DIVISION
# ==========================================

def restoring_unsigned(m, q, n):

    # A menggunakan n+1 bit
    a = "0" * (n + 1)

    # M diperluas menjadi n+1 bit
    m_extended = "0" + m

    steps = []

    steps.append({
        "cycle": 0,
        "e": a[0],
        "a": a[1:],
        "q": q,
        "action": "Inisialisasi"
    })

    for cycle in range(1, n + 1):

        # Geser gabungan A dan Q ke kiri
        combined = a + q
        shifted = combined[1:] + "0"

        a = shifted[:n + 1]
        q = shifted[n + 1:]

        # A = A - M
        a = subtract_bits(a, m_extended)

        if a[0] == "1":

            # Hasil negatif, kembalikan A
            a = add_bits(a, m_extended)

            # Q0 = 0
            q = q[:-1] + "0"

            action = "Shift Left, A-M negatif, Restore A, Q0=0"

        else:

            # Hasil positif atau nol
            # Q0 = 1
            q = q[:-1] + "1"

            action = "Shift Left, A-M positif, Q0=1"

        steps.append({
            "cycle": cycle,
            "e": a[0],
            "a": a[1:],
            "q": q,
            "action": action
        })

    remainder = a[1:]

    return q, remainder, steps


# ==========================================
# SIGNED RESTORING DIVISION
# ==========================================

def restoring_signed(m, q, n):

    # Simpan tanda bilangan
    m_negative = m[0] == "1"
    q_negative = q[0] == "1"

    # Ambil nilai magnitudo menggunakan
    # komplemen dua jika bilangan negatif
    m_magnitude = negate_bits(m) if m_negative else m
    q_magnitude = negate_bits(q) if q_negative else q

    # Pembagian magnitudo menggunakan restoring
    quotient_magnitude, remainder_magnitude, steps = (
        restoring_unsigned(m_magnitude, q_magnitude, n)
    )

    # Tanda hasil bagi = XOR tanda M dan Q
    quotient_negative = m_negative ^ q_negative

    # Tanda sisa mengikuti tanda dividend Q
    remainder_negative = q_negative

    # Kembalikan tanda hasil bagi
    if quotient_negative:
        quotient = negate_bits(quotient_magnitude)
    else:
        quotient = quotient_magnitude

    # Kembalikan tanda sisa
    if remainder_negative:
        remainder = negate_bits(remainder_magnitude)
    else:
        remainder = remainder_magnitude

    # Periksa overflow, misalnya -8 / -1 pada 4 bit
    quotient_decimal = binary_to_signed(quotient)

    if quotient_negative is False and quotient[0] == "1":
        raise ValueError(
            "Overflow: hasil bagi tidak dapat disimpan "
            "dalam jumlah bit bertanda yang dipilih."
        )

    return quotient, remainder, steps


# ==========================================
# TAMPILAN MODUL D
# ==========================================

def buka_modul_d(parent):

    window = tk.Toplevel(parent)
    window.title("MODUL D | Restoring Division")
    window.geometry("1100x780")
    window.minsize(850, 600)
    window.configure(bg="#0f172a")

    # ======================================
    # HEADER
    # ======================================

    header = tk.Frame(window, bg="#111827")
    header.pack(fill="x")

    tk.Label(
        header,
        text="MODUL D - RESTORING DIVISION",
        font=("Arial", 23, "bold"),
        fg="#38bdf8",
        bg="#111827"
    ).pack(pady=(15, 5))

    tk.Label(
        header,
        text="UNSIGNED AND SIGNED BINARY DIVISION",
        font=("Arial", 11),
        fg="white",
        bg="#111827"
    ).pack(pady=(0, 15))

    # ======================================
    # INPUT FRAME
    # ======================================

    input_frame = tk.LabelFrame(
        window,
        text="INPUT PEMBAGIAN",
        font=("Arial", 11, "bold"),
        bg="#1e293b",
        fg="white",
        padx=15,
        pady=12
    )

    input_frame.pack(
        fill="x",
        padx=20,
        pady=12
    )

    # Mode
    tk.Label(
        input_frame,
        text="Jenis Modul:",
        bg="#1e293b",
        fg="white"
    ).grid(row=0, column=0, padx=8, pady=8)

    mode_var = tk.StringVar(value="D1 - Unsigned")

    ttk.Combobox(
        input_frame,
        textvariable=mode_var,
        values=[
            "D1 - Unsigned",
            "D2 - Signed"
        ],
        state="readonly",
        width=20
    ).grid(row=0, column=1, padx=8)

    # Jumlah bit
    tk.Label(
        input_frame,
        text="Jumlah Bit:",
        bg="#1e293b",
        fg="white"
    ).grid(row=0, column=2, padx=8)

    bit_var = tk.StringVar(value="4")

    ttk.Combobox(
        input_frame,
        textvariable=bit_var,
        values=["4", "8", "16"],
        state="readonly",
        width=12
    ).grid(row=0, column=3, padx=8)

    # Jenis input
    tk.Label(
        input_frame,
        text="Jenis Input:",
        bg="#1e293b",
        fg="white"
    ).grid(row=1, column=0, padx=8, pady=10)

    type_var = tk.StringVar(value="Desimal")

    ttk.Combobox(
        input_frame,
        textvariable=type_var,
        values=["Desimal", "Biner"],
        state="readonly",
        width=20
    ).grid(row=1, column=1, padx=8)

    # Dividend Q
    tk.Label(
        input_frame,
        text="Q (Dividend):",
        bg="#1e293b",
        fg="white"
    ).grid(row=2, column=0, padx=8, pady=8)

    entry_q = tk.Entry(
        input_frame,
        width=20,
        font=("Arial", 11)
    )
    entry_q.grid(row=2, column=1, padx=8)

    # Divisor M
    tk.Label(
        input_frame,
        text="M (Divisor):",
        bg="#1e293b",
        fg="white"
    ).grid(row=2, column=2, padx=8)

    entry_m = tk.Entry(
        input_frame,
        width=20,
        font=("Arial", 11)
    )
    entry_m.grid(row=2, column=3, padx=8)

    # ======================================
    # HASIL SIMULASI
    # ======================================

    result_frame = tk.LabelFrame(
        window,
        text="HASIL SIMULASI",
        font=("Arial", 11, "bold"),
        bg="#1e293b",
        fg="white",
        padx=10,
        pady=10
    )

    result_frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=8
    )

    output = tk.Text(
        result_frame,
        bg="#020617",
        fg="#38bdf8",
        font=("Consolas", 10),
        wrap="none",
        relief="flat",
        padx=10,
        pady=10
    )

    output.pack(
        fill="both",
        expand=True
    )

    # ======================================
    # FUNGSI PROSES
    # ======================================

    def proses():

        try:
            n = int(bit_var.get())

            signed = mode_var.get() == "D2 - Signed"

            q_decimal, q_binary = parse_input(
                entry_q.get(),
                n,
                type_var.get(),
                signed
            )

            m_decimal, m_binary = parse_input(
                entry_m.get(),
                n,
                type_var.get(),
                signed
            )

            if m_decimal == 0:
                raise ValueError(
                    "Pembagian dengan nol tidak diperbolehkan."
                )

            if signed:
                quotient, remainder, steps = restoring_signed(
                    m_binary,
                    q_binary,
                    n
                )

                quotient_decimal = binary_to_signed(quotient)
                remainder_decimal = binary_to_signed(remainder)

            else:
                quotient, remainder, steps = restoring_unsigned(
                    m_binary,
                    q_binary,
                    n
                )

                quotient_decimal = binary_to_unsigned(quotient)
                remainder_decimal = binary_to_unsigned(remainder)

            output.delete("1.0", tk.END)

            output.insert(
                tk.END,
                "SIMULASI ALU - MODUL D\n"
            )

            output.insert(
                tk.END,
                "=" * 110 + "\n\n"
            )

            output.insert(
                tk.END,
                f"Jenis Modul : {mode_var.get()}\n"
            )

            output.insert(
                tk.END,
                f"Jumlah Bit  : {n}\n"
            )

            output.insert(
                tk.END,
                f"Q Desimal   : {q_decimal}\n"
            )

            output.insert(
                tk.END,
                f"Q Biner     : {q_binary}\n"
            )

            output.insert(
                tk.END,
                f"M Desimal   : {m_decimal}\n"
            )

            output.insert(
                tk.END,
                f"M Biner     : {m_binary}\n\n"
            )

            output.insert(
                tk.END,
                "TABEL SIKLUS RESTORING DIVISION\n"
            )

            output.insert(
                tk.END,
                "-" * 110 + "\n"
            )

            output.insert(
                tk.END,
                f"{'Siklus':>6} | {'E':^3} | "
                f"{'A':^{n}} | {'Q':^{n}} | Aksi\n"
            )

            output.insert(
                tk.END,
                "-" * 110 + "\n"
            )

            for step in steps:

                output.insert(
                    tk.END,
                    f"{step['cycle']:>6} | "
                    f"{step['e']} | "
                    f"{step['a']} | "
                    f"{step['q']} | "
                    f"{step['action']}\n"
                )

            output.insert(
                tk.END,
                "-" * 110 + "\n\n"
            )

            output.insert(
                tk.END,
                "HASIL AKHIR\n"
            )

            output.insert(
                tk.END,
                "=" * 110 + "\n"
            )

            output.insert(
                tk.END,
                f"Quotient Biner  : {quotient}\n"
            )

            output.insert(
                tk.END,
                f"Quotient Desimal: {quotient_decimal}\n"
            )

            output.insert(
                tk.END,
                f"Remainder Biner : {remainder}\n"
            )

            output.insert(
                tk.END,
                f"Remainder Desimal: {remainder_decimal}\n"
            )

            output.insert(
                tk.END,
                f"Jumlah Siklus   : {n}\n"
            )

            output.see(tk.END)

        except ValueError as error:

            messagebox.showerror(
                "Input Tidak Valid",
                str(error),
                parent=window
            )

    # ======================================
    # FUNGSI BERSIHKAN
    # ======================================

    def bersihkan():

        entry_q.delete(0, tk.END)
        entry_m.delete(0, tk.END)

        output.delete("1.0", tk.END)

        entry_q.focus()

    # ======================================
    # TOMBOL
    # ======================================

    button_frame = tk.Frame(
        window,
        bg="#0f172a"
    )

    button_frame.pack(
        side="bottom",
        fill="x",
        pady=12,
        before=result_frame
    )

    tk.Button(
        button_frame,
        text="PROSES PEMBAGIAN",
        command=proses,
        font=("Arial", 11, "bold"),
        bg="#2563eb",
        fg="white",
        activebackground="#1d4ed8",
        activeforeground="white",
        width=22,
        height=2,
        relief="flat",
        cursor="hand2"
    ).pack(
        side="left",
        padx=(20, 8)
    )

    tk.Button(
        button_frame,
        text="BERSIHKAN",
        command=bersihkan,
        font=("Arial", 11, "bold"),
        bg="#475569",
        fg="white",
        activebackground="#334155",
        activeforeground="white",
        width=15,
        height=2,
        relief="flat",
        cursor="hand2"
    ).pack(
        side="left",
        padx=8
    )
