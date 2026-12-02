class Mahasiswa:
    def __init__(self, nama, nilai):
        self.nama = nama
        self.nilai = nilai

    def __str__(self):
        return f"Nama: {self.nama}, Nilai: {self.nilai}"

    def __gt__(self, other):
        return self.nilai > other.nilai

    def __add__(self, other):
        return self.nilai + other.nilai

    def __mul__(self, faktor):
        return self.nilai * faktor

# Contoh penggunaan
a = Mahasiswa("Pouster", 80)
b = Mahasiswa("Ahmad", 90)

print(a)
print(b)

if b > a:
    print(f"{b.nama} memiliki nilai lebih tinggi")

print("Total nilai:", a + b)
print("Nilai Ahmad x 2 =", b * 2)
def __len__(self):
    return len(self.nama)
class Mahasiswa:
    def __init__(self, nama, nilai):
        self.nama = nama
        self.nilai = nilai

    def __eq__(self, other):
        return self.nilai == other.nilai


m1 = Mahasiswa("Ahmad", 90)
m2 = Mahasiswa("Budi", 90)

print(m1 == m2)
class Mahasiswa:
    def __init__(self, nama, nilai):
        self.nama = nama
        self.nilai = nilai

    def __str__(self):
        return f"Nama: {self.nama}, Nilai: {self.nilai}"

    def __gt__(self, other):
        return self.nilai > other.nilai

    def __add__(self, other):
        return self.nilai + other.nilai

    def __mul__(self, faktor):
        return self.nilai * faktor

    def __len__(self):
        return len(self.nama)

    def __eq__(self, other):
        return self.nilai == other.nilai


m1 = Mahasiswa("Ahmad", 90)
m2 = Mahasiswa("Budi", 90)
m3 = Mahasiswa("Siti", 80)

# Representasi string
print(m1)
print(m2)

# Perbandingan menggunakan ==
print("Ahmad dan Budi memiliki nilai sama:", m1 == m2)

# Operasi matematika
print("Jumlah nilai Ahmad dan Budi:", m1 + m2)
print("Nilai Ahmad x 2:", m1 * 2)

# Mengurutkan data mahasiswa
list_mahasiswa = [m1, m2, m3]

data_urut = sorted(list_mahasiswa, key=lambda x: x.nilai)

print("\nData setelah diurutkan:")

for mhs in data_urut:
    print(mhs)
