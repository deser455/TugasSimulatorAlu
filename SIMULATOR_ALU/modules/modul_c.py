
import tkinter as tk
from tkinter import ttk, messagebox


# ==========================================
# KONVERSI BILANGAN
# ==========================================

def decimal_to_binary(value, n):
    return format(value & ((1 << n) - 1), f"0{n}b")


def binary_to_signed(bits):
    n = len(bits)
    value = int(bits, 2)

    if bits[0] == "1":
        value -= (1 << n)

    return value


def parse_input(value, n, input_type):
    value = value.strip()

    if not value:
        raise ValueError("Masukkan nilai M dan Q terlebih dahulu.")

    if input_type == "Biner":
        if len(value) != n or any(bit not in "01" for bit in value):
            raise ValueError(
                f"Input biner harus terdiri dari tepat {n} bit."
            )

        return binary_to_signed(value), value

    number = int(value)

    minimum = -(1 << (n - 1))
    maximum = (1 << (n - 1)) - 1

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
# ARITHMETIC SHIFT RIGHT
# ==========================================

def arithmetic_shift_right(a, q, q_minus_1):
    combined = a + q + q_minus_1

    sign_bit = combined[0]

    shifted = sign_bit + combined[:-1]

    n = len(a)

    new_a = shifted[:n]
    new_q = shifted[n:n * 2]
    new_q_minus_1 = shifted[-1]

    return new_a, new_q, new_q_minus_1


# ==========================================
# ALGORITMA BOOTH
# ==========================================

def booth_multiply(m, q, n):

    a = "0" * n
    q_minus_1 = "0"

    steps = []

    steps.append({
        "cycle": 0,
        "a": a,
        "q": q,
        "qm1": q_minus_1,
        "action": "Inisialisasi"
    })

    for cycle in range(1, n + 1):

        pair = q[-1] + q_minus_1

        if pair == "01":
            a = add_bits(a, m)
            action = "A <- A + M"

        elif pair == "10":
            a = subtract_bits(a, m)
            action = "A <- A - M"

        else:
            action = "Tidak ada operasi"

        a, q, q_minus_1 = arithmetic_shift_right(
            a, q, q_minus_1
        )

        steps.append({
            "cycle": cycle,
            "a": a,
            "q": q,
            "qm1": q_minus_1,
            "action": action + ", Arithmetic Shift Right"
        })

    product = a + q

    return product, steps


# ==========================================
# TAMPILAN MODUL C
# ==========================================

def buka_modul_c(parent):

    window = tk.Toplevel(parent)
    window.title("MODUL C | Algoritma Booth")
    window.geometry("1050x750")
    window.minsize(850, 600)
    window.configure(bg="#0f172a")

    # ======================================
    # HEADER
    # ======================================

    header = tk.Frame(window, bg="#111827")
    header.pack(fill="x")

    tk.Label(
        header,
        text="MODUL C - ALGORITMA BOOTH",
        font=("Arial", 23, "bold"),
        fg="#38bdf8",
        bg="#111827"
    ).pack(pady=(15, 5))

    tk.Label(
        header,
        text="SIGNED BINARY MULTIPLICATION",
        font=("Arial", 11),
        fg="white",
        bg="#111827"
    ).pack(pady=(0, 15))

    # ======================================
    # INPUT
    # ======================================

    input_frame = tk.LabelFrame(
        window,
        text="INPUT PERKALIAN",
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

    tk.Label(
        input_frame,
        text="Jumlah Bit:",
        bg="#1e293b",
        fg="white"
    ).grid(row=0, column=0, padx=8, pady=8)

    bit_var = tk.StringVar(value="4")

    ttk.Combobox(
        input_frame,
        textvariable=bit_var,
        values=["4", "8", "16"],
        state="readonly",
        width=12
    ).grid(row=0, column=1, padx=8)

    tk.Label(
        input_frame,
        text="Jenis Input:",
        bg="#1e293b",
        fg="white"
    ).grid(row=0, column=2, padx=8)

    type_var = tk.StringVar(value="Desimal")

    ttk.Combobox(
        input_frame,
        textvariable=type_var,
        values=["Desimal", "Biner"],
        state="readonly",
        width=12
    ).grid(row=0, column=3, padx=8)

    tk.Label(
        input_frame,
        text="M (Multiplicand):",
        bg="#1e293b",
        fg="white"
    ).grid(row=1, column=0, padx=8, pady=10)

    entry_m = tk.Entry(
        input_frame,
        width=18,
        font=("Arial", 11)
    )

    entry_m.grid(row=1, column=1, padx=8)

    tk.Label(
        input_frame,
        text="Q (Multiplier):",
        bg="#1e293b",
        fg="white"
    ).grid(row=1, column=2, padx=8)

    entry_q = tk.Entry(
        input_frame,
        width=18,
        font=("Arial", 11)
    )

    entry_q.grid(row=1, column=3, padx=8)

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

            m_decimal, m_binary = parse_input(
                entry_m.get(),
                n,
                type_var.get()
            )

            q_decimal, q_binary = parse_input(
                entry_q.get(),
                n,
                type_var.get()
            )

            product, steps = booth_multiply(
                m_binary,
                q_binary,
                n
            )

            product_decimal = binary_to_signed(product)

            output.delete("1.0", tk.END)

            output.insert(
                tk.END,
                "SIMULASI ALU - MODUL C\n"
            )

            output.insert(
                tk.END,
                "=" * 100 + "\n\n"
            )

            output.insert(
                tk.END,
                f"Jumlah Bit : {n}\n"
            )

            output.insert(
                tk.END,
                f"M Desimal  : {m_decimal}\n"
            )

            output.insert(
                tk.END,
                f"M Biner    : {m_binary}\n"
            )

            output.insert(
                tk.END,
                f"Q Desimal  : {q_decimal}\n"
            )

            output.insert(
                tk.END,
                f"Q Biner    : {q_binary}\n\n"
            )

            output.insert(
                tk.END,
                "TABEL PROSES ALGORITMA BOOTH\n"
            )

            output.insert(
                tk.END,
                "-" * 100 + "\n"
            )

            output.insert(
                tk.END,
                f"{'Siklus':>6} | {'A':^{n}} | "
                f"{'Q':^{n}} | {'Q-1':^5} | Aksi\n"
            )

            output.insert(
                tk.END,
                "-" * 100 + "\n"
            )

            for step in steps:

                output.insert(
                    tk.END,
                    f"{step['cycle']:>6} | "
                    f"{step['a']} | "
                    f"{step['q']} | "
                    f"{step['qm1']} | "
                    f"{step['action']}\n"
                )

            output.insert(
                tk.END,
                "-" * 100 + "\n\n"
            )

            output.insert(
                tk.END,
                "HASIL AKHIR\n"
            )

            output.insert(
                tk.END,
                "=" * 100 + "\n"
            )

            output.insert(
                tk.END,
                f"Produk Biner  : {product}\n"
            )

            output.insert(
                tk.END,
                f"Produk Desimal: {product_decimal}\n"
            )

            output.insert(
                tk.END,
                f"Jumlah Siklus : {n}\n"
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

        entry_m.delete(0, tk.END)
        entry_q.delete(0, tk.END)

        output.delete("1.0", tk.END)

        entry_m.focus()

    # ======================================
    # TOMBOL PROSES DAN BERSIHKAN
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
        text="PROSES PERKALIAN",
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
