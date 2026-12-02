import tkinter as tk
from tkinter import ttk, messagebox

# ==================================
# 1. CLASS MAHASISWA (OOP)
# ==================================
class Mahasiswa:
    def __init__(self, nim, nama, jurusan, ipk):
        self.nim = nim
        self.nama = nama
        self.jurusan = jurusan
        self.ipk = ipk

    def info(self):
        return f"{self.nim} - {self.nama} - {self.jurusan} - {self.ipk}"

    def update_ipk(self, ipk_baru):
        self.ipk = ipk_baru


# ==================================
# 2. COLLECTION DICTIONARY
# ==================================
data_mahasiswa = {}


# ==================================
# MENAMPILKAN DATA KE TREEVIEW
# ==================================
def tampilkan_data():
    for item in tree.get_children():
        tree.delete(item)

    for mahasiswa in data_mahasiswa.values():
        tree.insert(
            "",
            tk.END,
            values=(
                mahasiswa.nim,
                mahasiswa.nama,
                mahasiswa.jurusan,
                mahasiswa.ipk
            )
        )


# ==================================
# TAMBAH DATA
# ==================================
def tambah():
    nim = entry_nim.get()
    nama = entry_nama.get()
    jurusan = entry_jurusan.get()
    ipk = entry_ipk.get()

    # 5.d Validasi Input
    if not nim or not nama or not jurusan or not ipk:
        messagebox.showerror(
            "Error",
            "Semua data harus diisi!"
        )
        return

    try:
        float(ipk)
    except ValueError:
        messagebox.showerror(
            "Error",
            "IPK harus berupa angka!"
        )
        return

    data_mahasiswa[nim] = Mahasiswa(
        nim,
        nama,
        jurusan,
        ipk
    )

    tampilkan_data()

    entry_nim.delete(0, tk.END)
    entry_nama.delete(0, tk.END)
    entry_jurusan.delete(0, tk.END)
    entry_ipk.delete(0, tk.END)

    messagebox.showinfo(
        "Sukses",
        "Data berhasil ditambahkan"
    )


# ==================================
# CARI DATA
# ==================================
def cari():
    kata_kunci = entry_nim.get().lower()

    for mahasiswa in data_mahasiswa.values():

        if (kata_kunci == mahasiswa.nim.lower() or
                kata_kunci == mahasiswa.nama.lower()):

            entry_nama.delete(0, tk.END)
            entry_nama.insert(0, mahasiswa.nama)

            entry_jurusan.delete(0, tk.END)
            entry_jurusan.insert(0, mahasiswa.jurusan)

            entry_ipk.delete(0, tk.END)
            entry_ipk.insert(0, mahasiswa.ipk)

            return

    messagebox.showwarning(
        "Pencarian",
        "Data tidak ditemukan"
    )


# ==================================
# UPDATE DATA
# ==================================
def update():
    nim = entry_nim.get()

    if nim in data_mahasiswa:
        data_mahasiswa[nim].nama = entry_nama.get()
        data_mahasiswa[nim].jurusan = entry_jurusan.get()
        data_mahasiswa[nim].update_ipk(
            entry_ipk.get()
        )

        tampilkan_data()

        messagebox.showinfo(
            "Sukses",
            "Data berhasil diupdate"
        )


# ==================================
# HAPUS DATA
# ==================================
def hapus():
    nim = entry_nim.get()

    if nim in data_mahasiswa:
        del data_mahasiswa[nim]

        tampilkan_data()

        messagebox.showinfo(
            "Sukses",
            "Data berhasil dihapus"
        )


# ==================================
# 3.d PENCARIAN NIM / NAMA
# ==================================
# Sudah digabung dalam fungsi cari()


# ==================================
# 3.e FILTER JURUSAN
# ==================================
def filter_jurusan():
    jurusan = entry_jurusan.get().lower()

    for item in tree.get_children():
        tree.delete(item)

    for mahasiswa in data_mahasiswa.values():
        if mahasiswa.jurusan.lower() == jurusan:

            tree.insert(
                "",
                tk.END,
                values=(
                    mahasiswa.nim,
                    mahasiswa.nama,
                    mahasiswa.jurusan,
                    mahasiswa.ipk
                )
            )


# ==================================
# 4.a HITUNG RATA-RATA IPK
# ==================================
def hitung_rata_rata_ipk():
    if len(data_mahasiswa) == 0:
        return 0

    total = 0

    for mahasiswa in data_mahasiswa.values():
        total += float(mahasiswa.ipk)

    return total / len(data_mahasiswa)


# ==================================
# TAMPILKAN RATA-RATA IPK
# ==================================
def tampil_rata_rata():
    rata = hitung_rata_rata_ipk()

    messagebox.showinfo(
        "Rata-rata IPK",
        f"Rata-rata IPK = {rata:.2f}"
    )


# ==================================
# 4.b IPK TERTINGGI
# ==================================
def ipk_tertinggi():

    if len(data_mahasiswa) == 0:
        return

    terbaik = max(
        data_mahasiswa.values(),
        key=lambda m: float(m.ipk)
    )

    messagebox.showinfo(
        "IPK Tertinggi",
        f"Nama : {terbaik.nama}\n"
        f"NIM : {terbaik.nim}\n"
        f"IPK : {terbaik.ipk}"
    )


# ==================================
# 4.c EXPORT FILE TEKS
# ==================================
def export_data():
    with open("data_mahasiswa.txt", "w") as file:

        for mahasiswa in data_mahasiswa.values():
            file.write(
                f"NIM: {mahasiswa.nim}, "
                f"Nama: {mahasiswa.nama}, "
                f"Jurusan: {mahasiswa.jurusan}, "
                f"IPK: {mahasiswa.ipk}\n"
            )

    messagebox.showinfo(
        "Export Berhasil",
        "Data berhasil disimpan ke data_mahasiswa.txt"
    )


# ==================================
# 3.a GUI INPUT
# ==================================
root = tk.Tk()
root.title("Manajemen Data Mahasiswa")
root.geometry("1000x550")

frame_input = tk.Frame(root)
frame_input.pack(pady=10)

tk.Label(frame_input, text="NIM").grid(row=0, column=0, padx=5, pady=5)
entry_nim = tk.Entry(frame_input, width=30)
entry_nim.grid(row=0, column=1)

tk.Label(frame_input, text="Nama").grid(row=1, column=0, padx=5, pady=5)
entry_nama = tk.Entry(frame_input, width=30)
entry_nama.grid(row=1, column=1)

tk.Label(frame_input, text="Jurusan").grid(row=2, column=0, padx=5, pady=5)
entry_jurusan = tk.Entry(frame_input, width=30)
entry_jurusan.grid(row=2, column=1)

tk.Label(frame_input, text="IPK").grid(row=3, column=0, padx=5, pady=5)
entry_ipk = tk.Entry(frame_input, width=30)
entry_ipk.grid(row=3, column=1)


# ==================================
# 3.b TOMBOL CRUD
# ==================================
frame_tombol = tk.Frame(root)
frame_tombol.pack(pady=10)

tk.Button(frame_tombol, text="Tambah", command=tambah).grid(row=0, column=0, padx=5)
tk.Button(frame_tombol, text="Cari", command=cari).grid(row=0, column=1, padx=5)
tk.Button(frame_tombol, text="Update", command=update).grid(row=0, column=2, padx=5)
tk.Button(frame_tombol, text="Hapus", command=hapus).grid(row=0, column=3, padx=5)
tk.Button(frame_tombol, text="Filter Jurusan", command=filter_jurusan).grid(row=0, column=4, padx=5)
tk.Button(frame_tombol, text="Tampilkan Semua", command=tampilkan_data).grid(row=0, column=5, padx=5)
tk.Button(frame_tombol, text="Rata-rata IPK", command=tampil_rata_rata).grid(row=0, column=6, padx=5)
tk.Button(frame_tombol, text="IPK Tertinggi", command=ipk_tertinggi).grid(row=0, column=7, padx=5)
tk.Button(frame_tombol, text="Export Data", command=export_data).grid(row=0, column=8, padx=5)


# ==================================
# 3.c TREEVIEW
# ==================================
tree = ttk.Treeview(
    root,
    columns=("NIM", "Nama", "Jurusan", "IPK"),
    show="headings"
)

tree.heading("NIM", text="NIM")
tree.heading("Nama", text="Nama")
tree.heading("Jurusan", text="Jurusan")
tree.heading("IPK", text="IPK")

tree.column("NIM", width=120)
tree.column("Nama", width=220)
tree.column("Jurusan", width=220)
tree.column("IPK", width=100)

tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

root.mainloop()