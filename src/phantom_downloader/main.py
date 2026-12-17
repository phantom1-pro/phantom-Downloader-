"""PHANTOM DOWNLOADER 4.0 desktop client.

Embedded Chromium browser and automatic Qt WebEngine download capture.
Cloud entitlements, ad verification and payment providers remain server-side
integration work and are deliberately not simulated in this client.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from datetime import datetime, timezone

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction
from PySide6.QtWebEngineCore import QWebEngineDownloadRequest, QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
try:
    from .payments import get_payment_methods
except ImportError:  # PyInstaller executes this file as the application entry point.
    from payments import get_payment_methods

from PySide6.QtWidgets import (
    QApplication, QFileDialog, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMainWindow, QMessageBox, QPushButton, QProgressBar, QStackedWidget,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
)


APP_DIR = Path.home() / "AppData" / "Local" / "PHANTOMDownloader"
DB_PATH = APP_DIR / "downloads.sqlite3"
DEFAULT_DOWNLOAD_DIR = Path.home() / "Downloads"


class DownloadStore:
    """Local history cache; never used as the authority for paid entitlements."""

    def __init__(self) -> None:
        APP_DIR.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(DB_PATH)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS downloads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                filename TEXT NOT NULL,
                path TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        self.db.commit()

    def add(self, url: str, filename: str, path: str) -> int:
        cur = self.db.execute(
            "INSERT INTO downloads(url, filename, path, status, created_at) VALUES(?,?,?,?,?)",
            (url, filename, path, "Starting", datetime.now(timezone.utc).isoformat()),
        )
        self.db.commit()
        return int(cur.lastrowid)

    def status(self, item_id: int, status: str) -> None:
        self.db.execute("UPDATE downloads SET status=? WHERE id=?", (status, item_id))
        self.db.commit()

    def recent(self, limit: int = 100) -> list[tuple]:
        return self.db.execute(
            "SELECT filename, path, status, created_at FROM downloads ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()


class DownloadRow:
    def __init__(self, request: QWebEngineDownloadRequest, item_id: int,
                 table: QTableWidget, row: int, store: DownloadStore) -> None:
        self.request = request
        self.item_id = item_id
        self.table = table
        self.row = row
        self.store = store
        self.name = QLabel(request.downloadFileName())
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.status_label = QLabel("Starting")
        self.pause_button = QPushButton("Pause")
        self.cancel_button = QPushButton("Cancel")
        self.pause_button.clicked.connect(self.toggle_pause)
        self.cancel_button.clicked.connect(request.cancel)
        table.setCellWidget(row, 0, self.name)
        table.setCellWidget(row, 1, self.progress)
        table.setCellWidget(row, 2, self.status_label)
        controls = QWidget()
        controls_layout = QHBoxLayout(controls)
        controls_layout.setContentsMargins(2, 0, 2, 0)
        controls_layout.addWidget(self.pause_button)
        controls_layout.addWidget(self.cancel_button)
        table.setCellWidget(row, 3, controls)
        request.receivedBytesChanged.connect(self.update_progress)
        request.totalBytesChanged.connect(self.update_progress)
        request.stateChanged.connect(self.update_state)
        self.update_progress()

    def toggle_pause(self) -> None:
        if self.request.isPaused():
            self.request.resume()
            self.pause_button.setText("Pause")
            self.status_label.setText("Downloading")
        else:
            self.request.pause()
            self.pause_button.setText("Resume")
            self.status_label.setText("Paused")
        self.store.status(self.item_id, self.status_label.text())

    def update_progress(self) -> None:
        total = self.request.totalBytes()
        received = self.request.receivedBytes()
        if total > 0:
            self.progress.setValue(int(received * 100 / total))
        else:
            self.progress.setRange(0, 0)
        self.name.setText(self.request.downloadFileName())

    def update_state(self, state) -> None:
        states = QWebEngineDownloadRequest.DownloadState
        if state == states.DownloadCompleted:
            label = "Completed"
            self.progress.setRange(0, 100)
            self.progress.setValue(100)
            self.pause_button.setEnabled(False)
            self.cancel_button.setEnabled(False)
        elif state == states.DownloadCancelled:
            label = "Cancelled"
            self.pause_button.setEnabled(False)
            self.cancel_button.setEnabled(False)
        else:
            label = "Downloading"
        self.status_label.setText(label)
        self.store.status(self.item_id, label)


class PhantomWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("PHANTOM DOWNLOADER 4.0")
        self.resize(1280, 820)
        self.setMinimumSize(960, 640)
        self.store = DownloadStore()
        self.download_rows: list[DownloadRow] = []
        self.download_dir = DEFAULT_DOWNLOAD_DIR
        self.download_dir.mkdir(parents=True, exist_ok=True)

        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        header = QHBoxLayout()
        brand = QLabel("PHANTOM DOWNLOADER 4.0")
        brand.setObjectName("brandTitle")
        header.addWidget(brand)
        header.addStretch(1)
        self.folder_button = QPushButton("Save folder")
        self.folder_button.clicked.connect(self.choose_folder)
        header.addWidget(self.folder_button)
        layout.addLayout(header)

        nav = QHBoxLayout()
        self.pages = QStackedWidget()
        for index, name in enumerate(("Home Dashboard", "Browser", "Download Manager", "Payments")):
            button = QPushButton(name)
            button.clicked.connect(lambda checked=False, i=index: self.pages.setCurrentIndex(i))
            nav.addWidget(button)
        layout.addLayout(nav)

        self.pages.addWidget(self.build_home())
        self.pages.addWidget(self.build_browser())
        self.pages.addWidget(self.build_downloads())
        self.pages.addWidget(self.build_payments())
        layout.addWidget(self.pages, 1)

        # Placeholder only: a real ad provider is not connected yet.
        self.banner = QLabel("FREE PLAN • BANNER AD SLOT — PROVIDER NOT CONNECTED")
        self.banner.setObjectName("bannerSlot")
        self.banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.banner.setMinimumHeight(48)
        layout.addWidget(self.banner)

        self.setCentralWidget(root)
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #101510; color: #e8f5e9; }
            QLabel#brandTitle { color: #39ff78; font-size: 23px; font-weight: 700; }
            QLabel#pageTitle { color: #39ff78; font-size: 20px; font-weight: 600; }
            QPushButton { background: #1d2b20; color: #e8f5e9; border: 1px solid #39ff78;
                          border-radius: 7px; padding: 8px 13px; }
            QPushButton:hover { background: #29452f; }
            QLineEdit, QTableWidget { background: #172019; color: #e8f5e9;
                                      border: 1px solid #38533e; padding: 6px; }
            QHeaderView::section { background: #203126; color: #39ff78; padding: 7px; }
            QProgressBar { border: 1px solid #38533e; border-radius: 4px; text-align: center; }
            QProgressBar::chunk { background: #39ff78; }
            QLabel#bannerSlot { background: #17221a; color: #a8d5b1;
                                border: 1px dashed #39ff78; border-radius: 6px; }
        """)

        profile = QWebEngineProfile.defaultProfile()
        profile.downloadRequested.connect(self.handle_download)
        self.restore_history()

    def page_title(self, title: str) -> QLabel:
        label = QLabel(title)
        label.setObjectName("pageTitle")
        return label

    def build_home(self) -> QWidget:
        page = QWidget()
        box = QVBoxLayout(page)
        box.addWidget(self.page_title("Home Dashboard"))
        box.addWidget(QLabel("Welcome to PHANTOM DOWNLOADER 4.0."))
        box.addWidget(QLabel("Open Browser to visit a website. Downloads started there are captured automatically."))
        box.addWidget(QLabel("Download history is stored locally on this Windows account."))
        box.addStretch(1)
        return page

    def build_browser(self) -> QWidget:
        page = QWidget()
        box = QVBoxLayout(page)
        box.addWidget(self.page_title("Chromium Browser"))
        toolbar = QHBoxLayout()
        self.back_button = QPushButton("←")
        self.forward_button = QPushButton("→")
        self.reload_button = QPushButton("Reload")
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Enter website address, e.g. https://example.com")
        self.go_button = QPushButton("Go")
        toolbar.addWidget(self.back_button)
        toolbar.addWidget(self.forward_button)
        toolbar.addWidget(self.reload_button)
        toolbar.addWidget(self.url_bar, 1)
        toolbar.addWidget(self.go_button)
        box.addLayout(toolbar)
        self.web = QWebEngineView()
        self.web.setUrl(QUrl("https://www.google.com"))
        self.web.urlChanged.connect(lambda url: self.url_bar.setText(url.toString()))
        self.back_button.clicked.connect(self.web.back)
        self.forward_button.clicked.connect(self.web.forward)
        self.reload_button.clicked.connect(self.web.reload)
        self.go_button.clicked.connect(self.navigate)
        self.url_bar.returnPressed.connect(self.navigate)
        box.addWidget(self.web, 1)
        return page

    def build_downloads(self) -> QWidget:
        page = QWidget()
        box = QVBoxLayout(page)
        box.addWidget(self.page_title("Download Manager"))
        self.download_table = QTableWidget(0, 4)
        self.download_table.setHorizontalHeaderLabels(["File", "Progress", "Status", "Actions"])
        self.download_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.download_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.download_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.download_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        box.addWidget(self.download_table, 1)
        return page

    def build_payments(self) -> QWidget:
        page = QWidget()
        box = QVBoxLayout(page)
        box.addWidget(self.page_title("Premium Payments"))
        box.addWidget(QLabel("Airtel Money Rwanda: 0735941430"))
        box.addWidget(QLabel("MTN MoMo Rwanda: 0790577820"))
        paypal = next(method for method in get_payment_methods() if method.key == "paypal")
        box.addWidget(QLabel(f"PayPal receiver: {paypal.receiver}"))
        box.addWidget(QLabel(
            "Payment verification and automatic Premium activation are not connected yet. "
            "Do not treat a receipt or screenshot as confirmation."
        ))
        box.addStretch(1)
        return page

    def navigate(self) -> None:
        value = self.url_bar.text().strip()
        if not value:
            return
        if "://" not in value:
            value = "https://" + value
        self.web.setUrl(QUrl.fromUserInput(value))

    def choose_folder(self) -> None:
        selected = QFileDialog.getExistingDirectory(
            self, "Choose download folder", str(self.download_dir)
        )
        if selected:
            self.download_dir = Path(selected)

    def handle_download(self, request: QWebEngineDownloadRequest) -> None:
        filename = Path(request.downloadFileName()).name or "download"
        request.setDownloadDirectory(str(self.download_dir))
        request.setDownloadFileName(filename)
        path = str(self.download_dir / filename)
        item_id = self.store.add(request.url().toString(), filename, path)
        row = self.download_table.rowCount()
        self.download_table.insertRow(row)
        item = DownloadRow(request, item_id, self.download_table, row, self.store)
        self.download_rows.append(item)
        request.accept()
        self.pages.setCurrentIndex(2)

    def restore_history(self) -> None:
        # Display completed and interrupted records as history; active Qt jobs
        # are owned by the browser process and cannot be resumed after app exit.
        for filename, path, status, created in self.store.recent():
            row = self.download_table.rowCount()
            self.download_table.insertRow(row)
            self.download_table.setItem(row, 0, QTableWidgetItem(filename))
            self.download_table.setItem(row, 1, QTableWidgetItem(status))
            self.download_table.setItem(row, 2, QTableWidgetItem(path))
            self.download_table.setItem(row, 3, QTableWidgetItem(created))


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("PHANTOM DOWNLOADER 4.0")
    window = PhantomWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
