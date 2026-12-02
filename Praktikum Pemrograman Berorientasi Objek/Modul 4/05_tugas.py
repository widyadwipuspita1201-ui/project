from abc import ABC, abstractmethod

# =========================
# 1. Abstraction
# =========================

class Pengguna(ABC):
    def __init__(self, nama):
        self.nama = nama

    @abstractmethod
    def akses(self):
        pass


class Member(Pengguna):
    def __init__(self, nama, poin):
        super().__init__(nama)
        self.poin = poin

    def akses(self):
        return f"{self.nama} memiliki hak akses member."

    # =========================
    # 2. Special Methods
    # =========================

    def __str__(self):
        return f"Member: {self.nama} - Poin: {self.poin}"

    def __add__(self, other):
        return self.poin + other.poin

    def __len__(self):
        return len(self.nama)


# =========================
# 4. Custom Exception
# =========================

class PoinTidakValidError(Exception):
    pass


# =========================
# 3. Exception Handling
# =========================

try:
    data = input("Masukkan poin: ")

    if data.strip() == "":
        raise ValueError("Input tidak boleh kosong!")

    poin = int(data)

    if poin < 0:
        raise PoinTidakValidError(
            "Poin tidak boleh negatif!"
        )

    print("Poin yang dimasukkan:", poin)

except ValueError as e:
    print("Error:", e)

except PoinTidakValidError as e:
    print("Error:", e)


# =========================
# 5. Buat 2 objek Member
# =========================

m1 = Member("Andi", 100)
m2 = Member("Budi", 50)

print("\n=== INFO MEMBER ===")
print(m1)
print(m2)

print("\n=== HAK AKSES ===")
print(m1.akses())
print(m2.akses())

print("\n=== JUMLAH POIN ===")
print("Jumlah poin =", m1 + m2)

print("\n=== PANJANG NAMA ===")
print("Panjang nama =", len(m1))-10
