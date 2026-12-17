
import tkinter as tk
from tkinter import ttk, messagebox


def decimal_to_binary(value, n):
    # Konversi desimal ke representasi komplemen-2 n-bit
    mask = (1 << n) - 1
    return format(value & mask, f"0{n}b")


def binary_to_signed(bits):
    # Mengubah representasi komplemen-2 menjadi desimal
    if bits[0] == "0":
        return int(bits, 2)

    inverted = "".join("1" if b == "0" else "0" for b in bits)
    magnitude, _ = add_binary(inverted, "0" * len(bits), 1)
    return -int(magnitude, 2)


def add_binary(a, b, initial_carry=0):
    """
    Penjumlahan biner manual menggunakan
    gerbang logika XOR, AND, dan OR.
    """
    n = len(a)
    result = ["0"] * n
    carries = []
    carry = initial_carry

    for pos in range(n):
        bit_a = int(a[n - 1 - pos])
        bit_b = int(b[n - 1 - pos])

        sum_bit = bit_a ^ bit_b ^ carry

        carry_out = (
            (bit_a & bit_b)
            | (bit_a & carry)
            | (bit_b & carry)
        )

        result[n - 1 - pos] = str(sum_bit)
        carries.append(carry_out)
        carry = carry_out

    return "".join(result), carries


def invert_binary(bits):
    return "".join("1" if b == "0" else "0" for b in bits)


def calculate(a, b, n, operation):
    minimum = -(1 << (n - 1))
    maximum = (1 << (n - 1)) - 1

    if not minimum <= a <= maximum:
        raise ValueError(f"A harus antara {minimum} dan {maximum}")

    if not minimum <= b <= maximum:
        raise ValueError(f"B harus antara {minimum} dan {maximum}")

    binary_a = decimal_to_binary(a, n)
    binary_b = decimal_to_binary(b, n)

    if operation == "Penjumlahan":
        operand_b = binary_b
        initial_carry = 0
        action = "A + B"

    else:
        operand_b = invert_binary(binary_b)
        initial_carry = 1
        action = "A + komplemen-2(B)"

    result, carries = add_binary(
        binary_a, operand_b, initial_carry
    )

    carry_in_sign = carries[n - 2]
    carry_out_sign = carries[n - 1]
    overflow = carry_in_sign ^ carry_out_sign

    decimal_result = binary_to_signed(result)

    return {
        "a": binary_a,
        "b": binary_b,
        "operand_b": operand_b,
        "result": result,
        "carries": carries,
        "carry_in_sign": carry_in_sign,
        "carry_out_sign": carry_out_sign,
        "overflow": overflow,
        "decimal_result": decimal_result,
        "action": action,
        "initial_carry": initial_carry
    }



def buka_modul(parent):
    window = tk.Toplevel(parent)
    window.title("MODUL A | Penjumlahan dan Pengurangan")
    window.geometry("1100x780")
    window.minsize(850, 600)
    window.configure(bg="#0f172a")

    # ======================================
    # HEADER - mengikuti tampilan Modul D
    # ======================================
    header = tk.Frame(window, bg="#111827")
    header.pack(fill="x")

    tk.Label(
        header,
        text="MODUL A - PENJUMLAHAN DAN PENGURANGAN",
        font=("Arial", 23, "bold"),
        fg="#38bdf8",
        bg="#111827"
    ).pack(pady=(15, 5))

    tk.Label(
        header,
        text="SIGNED BINARY ADDITION AND SUBTRACTION",
        font=("Arial", 11),
        fg="white",
        bg="#111827"
    ).pack(pady=(0, 15))

    # ======================================
    # INPUT FRAME
    # ======================================
    input_frame = tk.LabelFrame(
        window,
        text="INPUT PERHITUNGAN",
        font=("Arial", 11, "bold"),
        bg="#1e293b",
        fg="white",
        padx=15,
        pady=12
    )
    input_frame.pack(fill="x", padx=20, pady=12)

    # Jumlah bit
    tk.Label(
        input_frame,
        text="Jumlah Bit:",
        bg="#1e293b",
        fg="white"
    ).grid(row=0, column=0, padx=8, pady=8, sticky="w")

    bit_choice = ttk.Combobox(
        input_frame,
        values=["4", "8", "16"],
        state="readonly",
        width=20
    )
    bit_choice.set("8")
    bit_choice.grid(row=0, column=1, padx=8, sticky="w")

    # Operasi
    tk.Label(
        input_frame,
        text="Operasi:",
        bg="#1e293b",
        fg="white"
    ).grid(row=0, column=2, padx=8, sticky="w")

    operation = ttk.Combobox(
        input_frame,
        values=["Penjumlahan", "Pengurangan"],
        state="readonly",
        width=20
    )
    operation.set("Penjumlahan")
    operation.grid(row=0, column=3, padx=8, sticky="w")

    # Bilangan A
    tk.Label(
        input_frame,
        text="Bilangan A:",
        bg="#1e293b",
        fg="white"
    ).grid(row=1, column=0, padx=8, pady=10, sticky="w")

    input_a = tk.Entry(input_frame, width=22, font=("Arial", 11))
    input_a.grid(row=1, column=1, padx=8, sticky="w")

    # Bilangan B
    tk.Label(
        input_frame,
        text="Bilangan B:",
        bg="#1e293b",
        fg="white"
    ).grid(row=1, column=2, padx=8, sticky="w")

    input_b = tk.Entry(input_frame, width=22, font=("Arial", 11))
    input_b.grid(row=1, column=3, padx=8, sticky="w")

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
    output.pack(fill="both", expand=True)

    # ======================================
    # FUNGSI PROSES - LOGIKA MODUL A TETAP
    # ======================================
    def proses():
        try:
            n = int(bit_choice.get())
            a = int(input_a.get())
            b = int(input_b.get())

            data = calculate(a, b, n, operation.get())

            output.delete("1.0", tk.END)
            output.insert(tk.END, "SIMULASI ALU - MODUL A\n")
            output.insert(tk.END, "=" * 65 + "\n\n")

            output.insert(tk.END, f"Operasi       : {data['action']}\n")
            output.insert(tk.END, f"Jumlah bit    : {n}-bit\n\n")

            output.insert(tk.END, f"A Desimal     : {a}\n")
            output.insert(tk.END, f"A Biner       : {data['a']}\n")
            output.insert(tk.END, f"B Desimal     : {b}\n")
            output.insert(tk.END, f"B Biner       : {data['b']}\n")

            output.insert(tk.END, "\nLANGKAH ALGORITMA\n")
            output.insert(tk.END, "-" * 65 + "\n")
            output.insert(tk.END, f"Operand B     : {data['operand_b']}\n")
            output.insert(tk.END, f"Carry awal    : {data['initial_carry']}\n")

            output.insert(tk.END, "\nTABEL PROSES ADDER\n")
            output.insert(
                tk.END,
                "Posisi | A | B | Carry In | Hasil | Carry Out\n"
            )
            output.insert(tk.END, "-" * 65 + "\n")

            carry = data["initial_carry"]

            for pos in range(n):
                index = n - 1 - pos
                bit_a = int(data["a"][index])
                bit_b = int(data["operand_b"][index])
                carry_out = data["carries"][pos]
                sum_bit = data["result"][index]

                output.insert(
                    tk.END,
                    f"{index:6} | {bit_a} | {bit_b} |"
                    f"{carry:^8} | {sum_bit:^5} | {carry_out}\n"
                )
                carry = carry_out

            output.insert(tk.END, "\nHASIL AKHIR\n")
            output.insert(tk.END, "=" * 65 + "\n")
            output.insert(tk.END, f"Hasil Biner   : {data['result']}\n")
            output.insert(tk.END, f"Hasil Desimal : {data['decimal_result']}\n")
            output.insert(tk.END, f"Carry-in Sign : {data['carry_in_sign']}\n")
            output.insert(tk.END, f"Carry-out Sign: {data['carry_out_sign']}\n")
            output.insert(tk.END, f"Overflow      : {data['overflow']}\n")

            if data["overflow"]:
                output.insert(tk.END, "\nPERINGATAN: OVERFLOW TERDETEKSI!\n")
            else:
                output.insert(tk.END, "\nTidak terjadi overflow.\n")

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
        input_a.delete(0, tk.END)
        input_b.delete(0, tk.END)
        output.delete("1.0", tk.END)
        bit_choice.set("8")
        operation.set("Penjumlahan")
        input_a.focus()

    # ======================================
    # TOMBOL - mengikuti tampilan Modul D
    # ======================================
    button_frame = tk.Frame(window, bg="#0f172a")
    button_frame.pack(
        side="bottom",
        fill="x",
        pady=12,
        before=result_frame
    )

    tk.Button(
        button_frame,
        text="PROSES PERHITUNGAN",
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
    ).pack(side="left", padx=(20, 8))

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
    ).pack(side="left", padx=8)
