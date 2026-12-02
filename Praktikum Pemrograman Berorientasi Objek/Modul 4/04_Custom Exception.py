class UmurTerlaluMudaError(Exception):
    pass


class UmurTerlaluTuaError(Exception):
    pass


class AkunTidakDiizinkanError(Exception):
    pass


def set_umur(umur):
    if umur < 5:
        raise UmurTerlaluMudaError("Umur terlalu muda! Minimal 5 tahun.")

    if umur > 100:
        raise UmurTerlaluTuaError("Umur melebihi batas maksimum 100 tahun.")

    return umur


def daftar_akun(umur):
    if umur < 18:
        raise AkunTidakDiizinkanError(
            "Pendaftaran akun hanya untuk umur 18 tahun ke atas."
        )

    print("Akun berhasil didaftarkan.")


while True:
    try:
        u = int(input("Masukkan umur: "))
        umur = set_umur(u)

        print("Umur valid:", umur)

        daftar_akun(umur)

        break

    except ValueError:
        print("Input harus berupa bilangan bulat!")

    except UmurTerlaluMudaError as e:
        print(e)

    except UmurTerlaluTuaError as e:
        print(e)

    except AkunTidakDiizinkanError as e:
        print(e)
