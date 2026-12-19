"""Membuat diagram (Use Case, DFD 0/1, Flowchart, ERD, Class) dengan Graphviz."""
import subprocess
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "docs/img/diagram"
G = 'graph[fontname="Poppins",bgcolor="white",pad=0.3,dpi=110]; node[fontname="Poppins",fontsize=12]; edge[fontname="Poppins",fontsize=10,color="#C2185B"];'
PK, LV, WH = "#FFD0E4", "#E3D0FF", "#FFF0F6"


def render(name, dot):
    p = OUT / f"{name}.dot"
    p.write_text(dot, encoding="utf-8")
    subprocess.run(["dot", "-Tpng", str(p), "-o", str(OUT / f"{name}.png")], check=True)
    p.unlink()


# ---- USE CASE ----
uc = ["Registrasi", "Login", "Cek Kulit", "Lihat Hasil & Rekomendasi", "Ekspor PDF / Bacakan Hasil", "Rutinitas Harian (checklist)",
      "Kelola Riwayat (lihat/ubah/hapus)", "Lihat Katalog Produk", "Logout", "CRUD Produk", "CRUD Jenis Kulit",
      "CRUD Masalah Kulit", "CRUD Langkah Rutinitas", "CRUD Pengguna", "Input Suara"]
s = f'digraph{{rankdir=LR;{G} node[shape=ellipse,style=filled,fillcolor="{PK}",color="#E8559A"];\n'
s += 'subgraph cluster_s{label="Sistem SkinCek";style="rounded,filled";fillcolor="#FFF7FB";color="#E8559A";fontsize=16;\n'
for i, n in enumerate(uc):
    s += f'u{i}[label="{n}"];\n'
s += '}\nP[label="Pengguna",shape=box,style="rounded,filled",fillcolor="#E3D0FF",color="#7C4DFF",fontsize=15];\n'
s += 'A[label="Admin",shape=box,style="rounded,filled",fillcolor="#E3D0FF",color="#7C4DFF",fontsize=15];\n'
for i in (0, 1, 2, 3, 5, 6, 7, 8):
    s += f'P->u{i}[arrowhead=none];\n'
for i in (9, 10, 11, 12, 13):
    s += f'A->u{i}[arrowhead=none];\n'
s += 'A->P[arrowhead=empty,style=dashed,label="mewarisi"];\n'
s += 'u3->u2[style=dashed,label="«include»"];u4->u3[style=dashed,label="«extend»"];u14->u2[style=dashed,label="«extend»"];}'
render("usecase", s)

# ---- DFD 0 ----
ent = 'shape=box,style=filled,fillcolor="#E3D0FF"'
render("dfd0", f'digraph{{rankdir=LR;{G}\nP[label="Pengguna",{ent}];A[label="Admin",{ent}];'
       f'S[label="0\\nSistem SkinCek",shape=circle,style=filled,fillcolor="{PK}",width=1.8];'
       f'D[label="Database\\n(MySQL / SQLite)",shape=cylinder,style=filled,fillcolor="{WH}"];'
       'P->S[label="data login,\\njawaban kulit,\\ncentang rutinitas"];S->P[label="hasil analisis,\\nrekomendasi, PDF,\\nsuara"];'
       'A->S[label="data master"];S->A[label="laporan riwayat"];S->D[dir=both,label="simpan / baca"];}')

# ---- DFD 1 ----
proc = f'shape=circle,style=filled,fillcolor="{PK}"'
st = lambda i, n: f'{i}[shape=record,label="{{{i}|{n}}}",style=filled,fillcolor="{WH}"];'
render("dfd1", f'digraph{{rankdir=LR;{G}\nP[label="Pengguna",{ent}];A[label="Admin",{ent}];'
       'p1[label="1.0\\nAutentikasi",' + proc + '];p2[label="2.0\\nAnalisis Kulit",' + proc + '];'
       'p3[label="3.0\\nRutinitas\\nHarian",' + proc + '];p4[label="4.0\\nKelola\\nRiwayat",' + proc + '];'
       'p5[label="5.0\\nKelola\\nMaster",' + proc + '];'
       + st("D1", "master_user") + st("D2", "master_jenis_kulit") + st("D3", "master_masalah") + st("D4", "master_produk")
       + st("D5", "master_rutinitas") + st("D6", "trx_analisis + detail + rekomendasi") + st("D7", "trx_checkin") +
       'P->p1[label="username, password"];p1->D1[dir=both];P->p2[label="jawaban, masalah"];D2->p2;D3->p2;D4->p2;'
       'p2->D6;p2->P[label="hasil & rekomendasi"];P->p3[label="centang langkah"];D5->p3;p3->D7;p3->P[label="progress, streak"];'
       'D6->p4;p4->D6[label="ubah/hapus"];p4->P[label="riwayat"];A->p5[label="CRUD data master"];p5->D1;p5->D2;p5->D3;p5->D4;p5->D5;A->p4;}')

# ---- FLOWCHART ----
fc = f'digraph{{{G}node[style=filled,fillcolor="{PK}",color="#E8559A"];\n'
fc += 'a[label="Mulai",shape=box,style="rounded,filled"];b[label="Splash Screen (Lottie + loading)",shape=box];c[label="Halaman Login",shape=parallelogram];'
fc += 'd[label="Login valid?",shape=diamond,fillcolor="#E3D0FF"];r[label="Registrasi akun",shape=box];e[label="Dashboard",shape=box];'
fc += 'f[label="Pilih menu",shape=diamond,fillcolor="#E3D0FF"];g[label="Cek Kulit:\\n4 pertanyaan + pilih masalah\\n(boleh via suara)",shape=parallelogram];'
fc += 'h[label="Semua terisi?",shape=diamond,fillcolor="#E3D0FF"];i[label="Tentukan jenis kulit,\\nhitung skor, buat rekomendasi",shape=box];'
fc += 'j[label="Simpan transaksi\\n(trx_analisis, detail, rekomendasi)",shape=box];k[label="Tampilkan hasil\\n(PDF / suara)",shape=parallelogram];'
fc += 'l[label="Rutinitas Harian\\n(centang, streak)",shape=box];m[label="Riwayat:\\nlihat / ubah / hapus",shape=box];n[label="Katalog Produk",shape=box];'
fc += 'o[label="Admin?",shape=diamond,fillcolor="#E3D0FF"];q[label="CRUD Master Data",shape=box];t[label="Konfirmasi Logout",shape=box];'
fc += 'u[label="Halaman Perpisahan",shape=box];z[label="Selesai",shape=box,style="rounded,filled"];\n'
fc += 'a->b->c->d;d->e[label="Ya"];d->c[label="Tidak"];c->r[style=dashed,label="Daftar"];r->c;e->f;f->g[label="Cek Kulit"];g->h;h->g[label="Belum"];h->i[label="Ya"];i->j->k->f;'
fc += 'f->l[label="Rutinitas"];l->f;f->m[label="Riwayat"];m->f;f->n[label="Produk"];n->o;o->q[label="Ya"];o->f[label="Tidak"];q->f;f->t[label="Logout"];t->u->z;}'
render("flowchart", fc)

# ---- ERD ----
def tbl(name, cols, color):
    rows = "".join(f'<TR><TD ALIGN="LEFT">{c}</TD></TR>' for c in cols)
    return f'{name}[shape=plaintext,label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4"><TR><TD BGCOLOR="{color}"><B>{name}</B></TD></TR>{rows}</TABLE>>];\n'
e = f'digraph{{rankdir=LR;{G}edge[arrowhead=crow,arrowtail=tee,dir=both];\n'
e += tbl("master_user", ["<B>PK</B> id", "username", "nama", "password_hash", "salt", "role"], PK)
e += tbl("master_jenis_kulit", ["<B>PK</B> id", "nama", "deskripsi"], PK)
e += tbl("master_masalah", ["<B>PK</B> id", "nama", "bobot"], PK)
e += tbl("master_produk", ["<B>PK</B> id", "nama", "kategori", "FK jenis_kulit_id", "FK masalah_id", "harga", "deskripsi"], PK)
e += tbl("master_rutinitas", ["<B>PK</B> id", "nama", "waktu", "urutan"], PK)
e += tbl("trx_analisis", ["<B>PK</B> id", "FK user_id", "FK jenis_kulit_id", "skor", "catatan", "tanggal"], LV)
e += tbl("trx_analisis_masalah", ["<B>PK</B> id", "FK analisis_id", "FK masalah_id"], LV)
e += tbl("trx_rekomendasi", ["<B>PK</B> id", "FK analisis_id", "FK produk_id"], LV)
e += tbl("trx_checkin", ["<B>PK</B> id", "FK user_id", "FK rutinitas_id", "tanggal"], LV)
for a, b in [("master_user", "trx_analisis"), ("master_jenis_kulit", "trx_analisis"), ("master_jenis_kulit", "master_produk"),
             ("master_masalah", "master_produk"), ("trx_analisis", "trx_analisis_masalah"), ("master_masalah", "trx_analisis_masalah"),
             ("trx_analisis", "trx_rekomendasi"), ("master_produk", "trx_rekomendasi"), ("master_user", "trx_checkin"),
             ("master_rutinitas", "trx_checkin")]:
    e += f"{a}->{b};\n"
e += 'subgraph cluster_l{label="Pink = TABEL MASTER   |   Lavender = TABEL TRANSAKSI";fontsize=14;style=invis;l[shape=none,label=""];}}'
render("erd", e)

# ---- CLASS DIAGRAM ----
def cls(n, attrs, meths, fill=PK, title=None):
    return f'{n}[shape=record,style=filled,fillcolor="{fill}",label="{{{title or n}|{attrs}|{meths}}}"];\n'
c = f'digraph{{rankdir=BT;{G}edge[arrowhead=empty,color="#7C4DFF"];\n'
c += cls("BaseModel", "TABLE, FIELDS, SELECT\\l_data (enkapsulasi)\\l", "validate() «abstract»\\lsave() / delete()\\lfind() / rows()\\lapply_form()\\l", LV, "«abstract»\\nBaseModel")
for n, m in [("User", "set_password()\\lauthenticate()\\lregister()\\l"), ("JenisKulit", "validate()\\l"), ("Masalah", "validate()\\l"),
             ("Produk", "validate()\\l"), ("Rutinitas", "validate()\\l"), ("Analisis", "tren()\\lmasalah_list()\\lrekomendasi_list()\\l"),
             ("Checkin", "toggle()\\lstreak()\\lhari_ini()\\l")]:
    c += cls(n, "", m) + f'{n}->BaseModel;\n'
c += cls("Database", "engine : mysql atau sqlite\\l_instance (Singleton)\\l", "execute() / query()\\lscalar()\\l", WH)
c += cls("AnalisisService", "", "tentukan_jenis()\\lhitung_skor()\\lproses()\\l", WH)
c += cls("BasePage", "root, header\\l", "refresh()\\l", LV)
for n in ("CrudPage", "DashboardPage", "CekKulitPage", "RiwayatPage", "RutinitasPage"):
    c += cls(n, "", "refresh()\\l") + f"{n}->BasePage;\n"
c += 'edge[arrowhead=open,style=dashed,color="#C2185B"];AnalisisService->Analisis[label="membuat"];BaseModel->Database[label="memakai"];CekKulitPage->AnalisisService;}'
render("class", c)
print("diagram selesai")
