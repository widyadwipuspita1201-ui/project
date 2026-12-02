class Buku:
    def __init__(self, judul, penulis, tahun):
        self.judul = judul
        self.penulis = penulis
        self.tahun = tahun


# List berisi 5 objek buku
daftar_buku = [
    Buku("Laskar Pelangi", "Andrea Hirata", 2005),
    Buku("Bumi", "Tere Liye", 2014),
    Buku("Negeri 5 Menara", "Ahmad Fuadi", 2009),
    Buku("Dilan 1990", "Pidi Baiq", 2014),
    Buku("Ronggeng Dukuh Paruk", "Ahmad Tohari", 1982)
]

# Fungsi mencari buku berdasarkan penulis
def cari_buku(penulis):
    for buku in daftar_buku:
        if buku.penulis.lower() == penulis.lower():
            return buku
    return None
# Mencari buku berdasarkan penulis
hasil = cari_buku("Tere Liye")

# Menampilkan hasil pencarian
if hasil:
    print("Buku ditemukan:")
    print("Judul :", hasil.judul)
    print("Penulis :", hasil.penulis)
    print("Tahun :", hasil.tahun)
else:
    print("Buku tidak ditemukan.")