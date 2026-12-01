class Kendaraan:
    def __init__(self, merk, tahun):
        self.merk = merk
        self.tahun = tahun

    def info(self):
        return f"Kendaraan: {self.merk} ({self.tahun})"


class Mobil(Kendaraan):
    def __init__(self, merk, tahun, jumlah_pintu):
        super().__init__(merk, tahun)
        self.jumlah_pintu = jumlah_pintu

    def info(self):
        return f"Mobil: {self.merk}, {self.jumlah_pintu} pintu ({self.tahun})"


# Instansiasi objek
k = Kendaraan("Yamaha", 2020)
m = Mobil("Toyota", 2022, 4)

print("=== CONTOH DARI MODUL ===")
print(k.info())
print(m.info())


# --------------------------------
# B, C, D, E. Latihan Praktikum
# --------------------------------

class Person:
    def __init__(self, nama, umur):
        self.nama = nama
        self.umur = umur

    def info(self):
        return f"Nama: {self.nama}, Umur: {self.umur} tahun"


class Mahasiswa(Person):
    def __init__(self, nama, umur, nim):
        # menggunakan super() dari parent class
        super().__init__(nama, umur)
        self.nim = nim

    def info(self):
        return f"Nama: {self.nama}, Umur: {self.umur} tahun, NIM: {self.nim}"


# Instansiasi objek Mahasiswa
mhs = Mahasiswa("Budi", 20, "2310114001")

print("\n=== LATIHAN PRAKTIKUM ===")
print(mhs.info())
