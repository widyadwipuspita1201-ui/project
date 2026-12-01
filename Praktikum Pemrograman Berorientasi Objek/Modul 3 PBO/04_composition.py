class Penulis:
    def __init__(self, nama):
        self.nama = nama


class Buku:
    def __init__(self, judul, penulis):
        self.judul = judul
        self.penulis = penulis


# Instansiasi objek
penulis = Penulis("Tere Liye")
buku = Buku("Bumi", penulis)

# Menampilkan data
print("Judul Buku :", buku.judul)
print("Nama Penulis :", buku.penulis.nama)
