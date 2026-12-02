import tkinter as tk
from tkinter import messagebox

# Fungsi menampilkan isi Entry
def tampilkan():
    teks = entry.get()

    if teks:
        messagebox.showinfo("Hasil", f"Isi Entry: {teks}")
    else:
        messagebox.showwarning("Peringatan", "Entry masih kosong!")

# Fungsi menghapus isi Entry
def hapus():
    entry.delete(0, tk.END)


# Membuat window
root = tk.Tk()
root.title("Data Mahasiswa")
root.geometry("300x200")

# Label
label = tk.Label(root, text="Masukkan Nama:")
label.pack(pady=10)

# Entry
entry = tk.Entry(root, width=30)
entry.pack(pady=5)

# Button tampilkan
btn_tampil = tk.Button(root, text="Tampilkan", command=tampilkan)
btn_tampil.pack(pady=5)

# Button hapus
btn_hapus = tk.Button(root, text="Hapus", command=hapus)
btn_hapus.pack(pady=5)

# Menjalankan GUI
root.mainloop()
from tkinter import messagebox

def tampilkan():
    nama = entry.get()
    messagebox.showinfo("Hasil", f"Nama: {nama}")

button = tk.Button(root, text="Tampilkan", command=tampilkan)
import tkinter as tk
from tkinter import messagebox

# Fungsi menampilkan isi Entry
def tampilkan():
    nama = entry.get()
    messagebox.showinfo("Hasil", f"Nama: {nama}")

# Fungsi menghapus isi Entry
def hapus():
    entry.delete(0, tk.END)

root = tk.Tk()
root.title("Aplikasi GUI")
root.geometry("300x200")

# Label
label = tk.Label(root, text="Masukkan Nama:")
label.pack(pady=10)

# Entry
entry = tk.Entry(root, width=30)
entry.pack(pady=5)

# Button Tampilkan
btn_tampil = tk.Button(root, text="Tampilkan", command=tampilkan)
btn_tampil.pack(pady=5)

# Button Hapus
btn_hapus = tk.Button(root, text="Hapus", command=hapus)
btn_hapus.pack(pady=5)

root.mainloop()