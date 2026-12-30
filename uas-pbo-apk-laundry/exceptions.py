class LaundryError(Exception):
    """Induk semua error aplikasi Rezky Laundry."""

class DataTidakValid(LaundryError):
    """Dilempar kalo input pengguna tidak valid."""

class DatabaseError(LaundryError):
    """Dilempar kalo operasi database gagal."""