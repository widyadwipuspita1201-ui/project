import os
from abc import ABC, ABCMeta, abstractmethod
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import *

BASE = os.path.dirname(os.path.abspath(__file__))
STATUS = ["Menunggu", "Diproses", "Selesai", "Sudah Diambil"]
STYLE = """
QWidget {
    color: #10316B;
    font-family: 'Segoe UI';
    font-size: 13px;
}

QMainWindow, QDialog, QMessageBox {
    background: #F3F9FF;
}

QLabel, QCheckBox {
    background: transparent;
}

QScrollArea, QScrollArea > QWidget > QWidget {
    background: transparent;
    border: none;
}

QLabel#title {
    font-size: 23px;
    font-weight: bold;
}

QFrame#panel {
    background: white;
    border: 1px solid #DCEBFA;
    border-radius: 16px;
}

QPushButton {
    background: #E3F1FF;
    border: none;
    border-radius: 10px;
    padding: 9px 16px;
    font-weight: bold;
}

QPushButton:hover {
    background: #C7E3FF;
}

QPushButton#danger {
    background: #FFD9E0;
    color: #B4233C;
}

QTableWidget {
    background: white;
    alternate-background-color: #F6FAFF;
    border: 1px solid #DCEBFA;
    border-radius: 12px;
    gridline-color: #E8F1FB;
    selection-background-color: #CFE8FF;
    selection-color: #10316B;
}

QHeaderView::section {
    background: #E3F1FF;
    color: #10316B;
    border: none;
    padding: 10px;
    font-weight: bold;
}

QLineEdit, QComboBox, QSpinBox,
QDoubleSpinBox, QDateEdit {
    background: white;
    border: 1px solid #C5DFF5;
    border-radius: 10px;
    padding: 0px 10px;
    min-height: 36px;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
QDoubleSpinBox:focus, QDateEdit:focus {
    border: 2px solid #1687ED;
}
"""

def rp(n):
    return "Rp" + f"{int(n or 0):,}".replace(",", ".")

def picture(name, size, fallback):
    label = QLabel(alignment=Qt.AlignCenter)
    pix = QPixmap(os.path.join(BASE, "assets", name))
    if pix.isNull():
        label.setText(fallback)
    else:
        label.setPixmap(pix.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    return label

def button(text, slot, danger=False):
    b = QPushButton(text)
    b.setCursor(Qt.PointingHandCursor)
    b.clicked.connect(lambda: safely(b.window(), slot))
    if danger:
        b.setObjectName("danger")
    return b

def safely(parent, work):
    """Penanganan error terpusat."""
    try:
        work()
    except ValueError as e:
        QMessageBox.warning(parent, "Periksa input", str(e))
    except Exception as e:
        QMessageBox.critical(parent, "Terjadi kesalahan", str(e))

def bar(*widgets):
    layout = QHBoxLayout()
    for w in widgets:
        layout.addWidget(w)
    return layout

def table():
    t = QTableWidget()
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.setSelectionMode(QAbstractItemView.SingleSelection)
    t.setAlternatingRowColors(True)
    t.verticalHeader().setVisible(False)
    t.verticalHeader().setDefaultSectionSize(40)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    return t

def fill(t, heads, rows):
    t.setColumnCount(len(heads))
    t.setHorizontalHeaderLabels(heads)
    t.setRowCount(len(rows))
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            t.setItem(r, c, QTableWidgetItem(str(v if v is not None else "")))

def selected_id(t):
    if not t.selectionModel().hasSelection():
        raise ValueError("Pilih satu baris dulu.")
    return int(t.item(t.currentRow(), 0).text())

class Meta(type(QWidget), ABCMeta):
    pass

class Page(QWidget, ABC, metaclass=Meta):
    title = ""
    mascot = ""
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.box = QVBoxLayout(self)
        if self.mascot:
            row = QHBoxLayout()
            row.addStretch()
            row.addWidget(picture(self.mascot, 110, "🦦"))
            self.box.addLayout(row)
        self.build()

class CrudPage(Page):
    """Induk CRUD: turunan cukup menentukan tabel dan kolom."""
    table_name = ""
    fields = []   # (kolom, label, wajib)

    def build(self):
        self.search = QLineEdit(placeholderText="Cari nama...")
        self.search.textChanged.connect(lambda: safely(self, self.refresh))
        self.box.addLayout(bar(self.search, button("Tambah", self.add), button("Edit", self.edit),
                               button("Hapus", self.delete, True)))
        self.grid = table()
        self.box.addWidget(self.grid)

    def refresh(self):
        cols = ",".join(f[0] for f in self.fields)
        rows = self.db.query(f"SELECT id,{cols} FROM {self.table_name} WHERE nama LIKE ? ORDER BY id DESC",
                             (f"%{self.search.text()}%",))
        fill(self.grid, ["ID"] + [f[1] for f in self.fields], rows)

    def validate(self, data):
        for (_, label, required), value in zip(self.fields, data):
            if required and not value:
                raise ValueError(f"{label} wajib diisi.")

    def form(self, values):
        dialog = QDialog(self)
        dialog.setWindowTitle(self.title)
        layout = QFormLayout(dialog)
        inputs = [QLineEdit(str(v or "")) for v in values]
        for (_, label, _), w in zip(self.fields, inputs):
            layout.addRow(label, w)
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        if not dialog.exec():
            return None
        data = [w.text().strip() for w in inputs]
        self.validate(data)
        return data

    def add(self):
        data = self.form([""] * len(self.fields))
        if data:
            cols = ",".join(f[0] for f in self.fields)
            marks = ",".join(["?"] * len(data))
            self.db.execute(f"INSERT INTO {self.table_name}({cols}) VALUES({marks})", data)
            self.refresh()

    def edit(self):
        key = selected_id(self.grid)
        row = self.grid.currentRow()
        data = self.form([self.grid.item(row, i + 1).text() for i in range(len(self.fields))])
        if data:
            sets = ",".join(f"{f[0]}=?" for f in self.fields)
            self.db.execute(f"UPDATE {self.table_name} SET {sets} WHERE id=?", data + [key])
            self.refresh()

    def delete(self):
        key = selected_id(self.grid)
        if QMessageBox.question(self, "Hapus", "Hapus data ini?") == QMessageBox.Yes:
            self.db.execute(f"DELETE FROM {self.table_name} WHERE id=?", (key,))
            self.refresh()