class Pelanggan:
    def __init__(self, id_pelanggan, nama, email):
        self.id_pelanggan = id_pelanggan
        self.nama = nama
        self.email = email

    def info(self):
        return f"ID: {self.id_pelanggan}, Nama: {self.nama}, Email: {self.email}"


# b. Dictionary berisi objek pelanggan
daftar_pelanggan = {
    "P001": Pelanggan("P001", "Andi", "andi@gmail.com"),
    "P002": Pelanggan("P002", "Budi", "budi@gmail.com"),
    "P003": Pelanggan("P003", "Citra", "citra@gmail.com")
}


# c. Fungsi menambah pelanggan
def tambah_pelanggan(id_pelanggan, nama, email):
    daftar_pelanggan[id_pelanggan] = Pelanggan(id_pelanggan, nama, email)


# Fungsi menghapus pelanggan
def hapus_pelanggan(id_pelanggan):
    if id_pelanggan in daftar_pelanggan:
        del daftar_pelanggan[id_pelanggan]


# Fungsi mencari pelanggan
def cari_pelanggan(id_pelanggan):
    return daftar_pelanggan.get(id_pelanggan)


# Contoh penggunaan fungsi
tambah_pelanggan("P004", "Dina", "dina@gmail.com")

hasil = cari_pelanggan("P002")
if hasil:
    print("Pelanggan ditemukan:")
    print(hasil.info())

hapus_pelanggan("P001")


# d. Menampilkan seluruh daftar pelanggan
print("\n=== Daftar Pelanggan ===")
for id_pelanggan, pelanggan in daftar_pelanggan.items():
    print(pelanggan.info())