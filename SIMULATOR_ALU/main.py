
import tkinter as tk
from tkinter import ttk

from modules.modul_a import buka_modul
from modules.modul_b import buka_modul_b
from modules.modul_c import buka_modul_c
from modules.modul_d import buka_modul_d
from modules.modul_e import buka_modul_e


class SimulatorALU:

    def __init__(self, root):
        self.root = root
        self.root.title("SIMULATOR ALU | Arsitektur Komputer")
        self.root.geometry("1000x700")
        self.root.configure(bg="#0f172a")

        self.buat_tampilan()

    def buat_tampilan(self):

        # HEADER
        header = tk.Frame(
            self.root,
            bg="#111827",
            height=110
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="SIMULATOR ALU",
            font=("Arial", 28, "bold"),
            fg="#38bdf8",
            bg="#111827"
        ).pack(pady=(20, 5))

        tk.Label(
            header,
            text="BINARY ARITHMETIC LOGIC UNIT",
            font=("Arial", 11),
            fg="white",
            bg="#111827"
        ).pack()

        # CONTAINER MENU
        container = tk.Frame(
            self.root,
            bg="#0f172a"
        )
        container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

        tk.Label(
            container,
            text="MENU UTAMA",
            font=("Arial", 18, "bold"),
            fg="white",
            bg="#0f172a"
        ).pack(pady=15)

        # DAFTAR MODUL
        modules = [
            ("MODUL A", "Penjumlahan dan Pengurangan"),
            ("MODUL B", "Perkalian Unsigned"),
            ("MODUL C", "Algoritma Booth"),
            ("MODUL D", "Pembagian Restoring"),
            ("MODUL E", "Floating Point 32-bit")
        ]

        # TOMBOL MENU
        for nama, deskripsi in modules:

            tk.Button(
                container,
                text=f"{nama}  |  {deskripsi}",
                font=("Arial", 12, "bold"),
                bg="#1e293b",
                fg="white",
                activebackground="#2563eb",
                activeforeground="white",
                width=45,
                height=2,
                relief="flat",
                command=lambda n=nama: self.pilih_modul(n)
            ).pack(pady=7)

        # STATUS
        self.status = tk.Label(
            container,
            text="Silakan pilih modul untuk memulai simulasi.",
            font=("Arial", 11),
            fg="#94a3b8",
            bg="#0f172a"
        )
        self.status.pack(pady=20)

    # FUNGSI MEMILIH MODUL
    def pilih_modul(self, nama):

        if nama == "MODUL A":
            buka_modul(self.root)

        elif nama == "MODUL B":
            buka_modul_b(self.root)

        elif nama == "MODUL C":
            buka_modul_c(self.root)

        elif nama == "MODUL D":
            buka_modul_d(self.root)

        elif nama == "MODUL E":
            buka_modul_e(self.root)


# MENJALANKAN PROGRAM
if __name__ == "__main__":

    root = tk.Tk()

    aplikasi = SimulatorALU(root)

    root.mainloop()
