import tkinter as tk
from tkinter import ttk, messagebox


def add_unsigned(a, b, n):
    """Penjumlahan biner manual, menghasilkan carry dan sum."""
    carry = 0
    result = ["0"] * n

    for i in range(n - 1, -1, -1):
        x = int(a[i])
        y = int(b[i])

        bit = x ^ y ^ carry
        next_carry = (x & y) | (x & carry) | (y & carry)

        result[i] = str(bit)
        carry = next_carry

    return carry, "".join(result)


def shift_right(c, a, q):
    """Logical shift right pada gabungan C, A, Q."""
    combined = c + a + q
    shifted = "0" + combined[:-1]

    return shifted[0], shifted[1:len(a) + 1], shifted[len(a) + 1:]


def multiply_unsigned(m, q, n):
    """Algoritma unsigned shift-and-add."""
    c = "0"
    a = "0" * n
    count = n
    steps = []

    steps.append({
        "cycle": 0,
        "c": c,
        "a": a,
        "q": q,
        "action": "Inisialisasi"
    })

    while count > 0:
        action = ""

        if q[-1] == "1":
            carry, a = add_unsigned(a, m, n)
            c = str(carry)
            action = "A ← A + M"
        else:
            action = "Tidak ada penjumlahan"

        c, a, q = shift_right(c, a, q)

        steps.append({
            "cycle": n - count + 1,
            "c": c,
            "a": a,
            "q": q,
            "action": action + ", Shift Right"
        })

        count -= 1

    product = a + q

    return product, steps


def buka_modul_b(parent):
    window = tk.Toplevel(parent)
    window.title("MODUL B | Unsigned Shift-and-Add")
    window.geometry("1100x780")
    window.minsize(850, 600)
    window.configure(bg="#0f172a")

    # ======================================
    # STYLE COMBOBOX
    # ======================================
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

    # ======================================
    # HEADER
    # ======================================
    header = tk.Frame(window, bg="#111827")
    header.pack(fill="x")

    tk.Label(
        header,
        text="MODUL B - UNSIGNED MULTIPLICATION",
        font=("Arial", 23, "bold"),
        fg="#38bdf8",
        bg="#111827"
    ).pack(pady=(15, 5))

    tk.Label(
        header,
        text="BINARY MULTIPLICATION USING SHIFT-AND-ADD",
        font=("Arial", 11),
        fg="white",
        bg="#111827"
    ).pack(pady=(0, 15))

    # ======================================
    # INPUT FRAME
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

    # Jumlah bit
    tk.Label(
        input_frame,
        text="Jumlah Bit:",
        bg="#1e293b",
        fg="white"
    ).grid(row=0, column=0, padx=8, pady=8, sticky="w")

    bit_var = tk.StringVar(value="4")
    ttk.Combobox(
        input_frame,
        textvariable=bit_var,
        values=["4", "8", "16"],
        state="readonly",
        width=18
    ).grid(row=0, column=1, padx=8, sticky="w")

    # Jenis input
    tk.Label(
        input_frame,
        text="Jenis Input:",
        bg="#1e293b",
        fg="white"
    ).grid(row=1, column=0, padx=8, pady=10, sticky="w")

    type_var = tk.StringVar(value="Biner")
    ttk.Combobox(
        input_frame,
        textvariable=type_var,
        values=["Biner", "Desimal"],
        state="readonly",
        width=18
    ).grid(row=1, column=1, padx=8, sticky="w")

    # Multiplicand M
    tk.Label(
        input_frame,
        text="M (Multiplicand):",
        bg="#1e293b",
        fg="white"
    ).grid(row=2, column=0, padx=8, pady=8, sticky="w")

    entry_m = tk.Entry(
        input_frame,
        width=22,
        font=("Arial", 11)
    )
    entry_m.grid(row=2, column=1, padx=8, sticky="w")

    # Multiplier Q
    tk.Label(
        input_frame,
        text="Q (Multiplier):",
        bg="#1e293b",
        fg="white"
    ).grid(row=2, column=2, padx=8, pady=8, sticky="w")

    entry_q = tk.Entry(
        input_frame,
        width=22,
        font=("Arial", 11)
    )
    entry_q.grid(row=2, column=3, padx=8, sticky="w")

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
        insertbackground="white",
        font=("Consolas", 10),
        wrap="none",
        relief="flat",
        padx=10,
        pady=10
    )
    output.pack(fill="both", expand=True)

    # ======================================
    # FUNGSI PROSES
    # ======================================
    def proses():
        try:
            n = int(bit_var.get())
            max_value = (1 << n) - 1

            if type_var.get() == "Biner":
                raw_m = entry_m.get().strip()
                raw_q = entry_q.get().strip()

                if not raw_m or not raw_q:
                    raise ValueError("Kedua input harus diisi.")

                if any(bit not in "01" for bit in raw_m + raw_q):
                    raise ValueError(
                        "Input biner hanya boleh berisi 0 dan 1."
                    )

                if len(raw_m) > n or len(raw_q) > n:
                    raise ValueError(f"Maksimal {n} bit.")

                m_value = int(raw_m, 2)
                q_value = int(raw_q, 2)

            else:
                m_value = int(entry_m.get())
                q_value = int(entry_q.get())

            if not 0 <= m_value <= max_value:
                raise ValueError(
                    f"M harus antara 0 dan {max_value}."
                )

            if not 0 <= q_value <= max_value:
                raise ValueError(
                    f"Q harus antara 0 dan {max_value}."
                )

            m = format(m_value, f"0{n}b")
            q = format(q_value, f"0{n}b")

            product, steps = multiply_unsigned(m, q, n)

            output.delete("1.0", tk.END)

            output.insert(tk.END, "SIMULASI ALU - MODUL B\n")
            output.insert(tk.END, "=" * 75 + "\n\n")

            output.insert(tk.END, f"Jumlah Bit : {n}\n")
            output.insert(tk.END, f"M Desimal  : {m_value}\n")
            output.insert(tk.END, f"M Biner    : {m}\n")
            output.insert(tk.END, f"Q Desimal  : {q_value}\n")
            output.insert(tk.END, f"Q Biner    : {q}\n\n")

            output.insert(tk.END, "TABEL SIKLUS SHIFT-AND-ADD\n")
            output.insert(tk.END, "-" * 75 + "\n")
            output.insert(
                tk.END,
                "Siklus | C | A              | Q              | Aksi\n"
            )
            output.insert(tk.END, "-" * 75 + "\n")

            for step in steps:
                output.insert(
                    tk.END,
                    f"{step['cycle']:6} | {step['c']} | "
                    f"{step['a']} | {step['q']} | "
                    f"{step['action']}\n"
                )

            output.insert(tk.END, "\nHASIL AKHIR\n")
            output.insert(tk.END, "=" * 75 + "\n")
            output.insert(tk.END, f"Produk Biner  : {product}\n")
            output.insert(
                tk.END,
                f"Produk Desimal: {int(product, 2)}\n"
            )
            output.insert(
                tk.END,
                f"Verifikasi    : {m_value} x {q_value} = "
                f"{int(product, 2)}\n"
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
        bit_var.set("4")
        type_var.set("Biner")
        entry_m.focus()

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
