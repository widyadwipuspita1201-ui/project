from exceptions import DataTidakValid # type: ignore

class Pelanggan:
    def __init__(self, nama, telepon, alamat=""):
        self.__nama = ""
        self.__telepon = ""
        self.alamat = alamat
        self.nama = nama        # lewat setter, jadi tervalidasi
        self.telepon = telepon  # lewat setter juga

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        if not str(nilai).strip():
            raise DataTidakValid("Nama pelanggan wajib diisi.")
        self.__nama = str(nilai).strip()

    @property
    def telepon(self):
        return self.__telepon

    @telepon.setter
    def telepon(self, nilai):
        nilai = str(nilai).strip()
        if not nilai.lstrip("+").isdigit():
            raise DataTidakValid("Nomor telepon hanya boleh angka.")
        self.__telepon = nilai

    def __str__(self):
        return f"{self.__nama} ({self.__telepon})"

    def __repr__(self):
        return f"Pelanggan(nama={self.__nama!r}, telepon={self.__telepon!r})"

class Layanan:
    def __init__(self, nama, harga, satuan):
        self.__nama = ""
        self.__harga = 0
        self.satuan = satuan
        self.nama = nama
        self.harga = harga

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        if not str(nilai).strip():
            raise DataTidakValid("Nama layanan wajib diisi.")
        self.__nama = str(nilai).strip()

    @property
    def harga(self):
        return self.__harga

    @harga.setter
    def harga(self, nilai):
        if int(nilai) <= 0:
            raise DataTidakValid("Harga layanan harus lebih dari 0.")
        self.__harga = int(nilai)

    def __str__(self):
        return f"{self.__nama} - Rp{self.__harga}/{self.satuan}"

    def __repr__(self):
        return f"Layanan(nama={self.__nama!r}, harga={self.__harga!r})"