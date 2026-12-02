import tkinter as tk

# Fungsi konversi suhu
def konversi():
    celsius = float(entry.get())
    fahrenheit = (celsius * 9/5) + 32
    hasil.config(text=f"Hasil: {fahrenheit} °F")

# Window
root = tk.Tk()
root.title("Konversi Suhu")
root.geometry("300x200")

# Label
label = tk.Label(root, text="Masukkan Suhu Celsius")
label.pack(pady=10)

# Entry
entry = tk.Entry(root)
entry.pack(pady=5)

# Button
button = tk.Button(root, text="Konversi", command=konversi)
button.pack(pady=10)

# Label hasil
hasil = tk.Label(root, text="Hasil:")
hasil.pack(pady=10)

root.mainloop()
import tkinter as tk
class KonversiSuhu:
    def __init__(self, root):
        self.root = root
        self.root.title("Konversi Suhu")
        self.root.geometry("300x200")

        # Label
        self.label = tk.Label(root, text="Masukkan Suhu Celsius")
        self.label.pack(pady=10)

        # Entry
        self.entry = tk.Entry(root)
        self.entry.pack(pady=5)

        # Button
        self.button = tk.Button(root, text="Konversi", command=self.konversi)
        self.button.pack(pady=10)

        # Label hasil
        self.hasil = tk.Label(root, text="Hasil:")
        self.hasil.pack(pady=10)

    def konversi(self):
        celsius = float(self.entry.get())
        fahrenheit = (celsius * 9/5) + 32
        self.hasil.config(text=f"Hasil: {fahrenheit} °F")
if __name__ == "__main__":
    root = tk.Tk()
    app = KonversiSuhu(root)
    root.mainloop()
    import tkinter as tk
from tkinter import messagebox
class KonversiSuhu:
    def __init__(self, root):
        self.root = root
        self.root.title("Konversi Suhu")
        self.root.geometry("300x200")
        # Label
        self.label = tk.Label(root, text="Masukkan Suhu Celsius")
        self.label.pack(pady=10)

        # Entry
        self.entry = tk.Entry(root)
        self.entry.pack(pady=5)

        # Button
        self.button = tk.Button(root, text="Konversi", command=self.konversi)
        self.button.pack(pady=10)

        # Label Hasil
        self.hasil = tk.Label(root, text="Hasil:")
        self.hasil.pack(pady=10)

    def konversi(self):
        try:
            celsius = float(self.entry.get())
            fahrenheit = (celsius * 9/5) + 32
            self.hasil.config(text=f"Hasil: {fahrenheit:.2f} °F")
        except ValueError:
            messagebox.showerror(
                "Error",
                "Masukkan angka yang valid!"
            )
if __name__ == "__main__":
    root = tk.Tk()
    app = KonversiSuhu(root)
    root.mainloop()