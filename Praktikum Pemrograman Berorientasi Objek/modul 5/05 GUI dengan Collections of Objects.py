import tkinter as tk

# Fungsi tambah tugas
def tambah_tugas():
    tugas = entry.get()
    if tugas:
        listbox.insert(tk.END, tugas)
        entry.delete(0, tk.END)

# Window
root = tk.Tk()
root.title("To-Do List")
root.geometry("300x300")

# Entry
entry = tk.Entry(root, width=30)
entry.pack(pady=10)

# Button Tambah
btn_tambah = tk.Button(root, text="Tambah Tugas", command=tambah_tugas)
btn_tambah.pack(pady=5)

# Listbox
listbox = tk.Listbox(root, width=35)
listbox.pack(pady=10)

root.mainloop()
class Tugas:
    def __init__(self, nama):
        self.nama = nama
        self.selesai = False

daftar_tugas = []
def tambah_tugas():
    nama = entry.get()

    if nama:
        tugas_baru = Tugas(nama)
        daftar_tugas.append(tugas_baru)

        listbox.insert(tk.END, tugas_baru.nama)
        entry.delete(0, tk.END)
        import tkinter as tk
from tkinter import simpledialog

class Tugas:
    def __init__(self, nama):
        self.nama = nama
        self.selesai = False

daftar_tugas = []

def refresh_list():
    listbox.delete(0, tk.END)

    for tugas in daftar_tugas:
        status = "✓ " if tugas.selesai else ""
        listbox.insert(tk.END, status + tugas.nama)

def tambah_tugas():
    nama = entry.get()

    if nama:
        daftar_tugas.append(Tugas(nama))
        refresh_list()
        entry.delete(0, tk.END)

def hapus_tugas():
    pilihan = listbox.curselection()

    if pilihan:
        del daftar_tugas[pilihan[0]]
        refresh_list()

def edit_tugas():
    pilihan = listbox.curselection()

    if pilihan:
        tugas_baru = simpledialog.askstring(
            "Edit Tugas",
            "Masukkan tugas baru:"
        )

        if tugas_baru:
            daftar_tugas[pilihan[0]].nama = tugas_baru
            refresh_list()

def selesai_tugas():
    pilihan = listbox.curselection()

    if pilihan:
        daftar_tugas[pilihan[0]].selesai = True
        refresh_list()

root = tk.Tk()
root.title("To-Do List")
root.geometry("400x350")

entry = tk.Entry(root, width=35)
entry.pack(pady=10)

tk.Button(root, text="Tambah", command=tambah_tugas).pack(pady=2)
tk.Button(root, text="Hapus", command=hapus_tugas).pack(pady=2)
tk.Button(root, text="Edit", command=edit_tugas).pack(pady=2)
tk.Button(root, text="Selesai", command=selesai_tugas).pack(pady=2)

listbox = tk.Listbox(root, width=40, height=10)
listbox.pack(pady=10)

root.mainloop()