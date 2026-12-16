"""Initial PHANTOM DOWNLOADER desktop shell.

This is a UI scaffold only. Download interception, accounts, ads, payments,
and cloud entitlements are intentionally not represented as working features yet.
"""
from __future__ import annotations

import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QLabel, QMainWindow, QPushButton, QStackedWidget,
    QVBoxLayout, QWidget, QHBoxLayout
)


class PhantomWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("PHANTOM DOWNLOADER 4.0")
        self.resize(1200, 760)
        self.setMinimumSize(900, 600)

        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        header = QLabel("PHANTOM DOWNLOADER 4.0")
        header.setObjectName("brandTitle")
        layout.addWidget(header)

        nav = QHBoxLayout()
        self.pages = QStackedWidget()
        page_names = ["Home Dashboard", "Browser", "Download Manager"]
        for index, name in enumerate(page_names):
            button = QPushButton(name)
            button.clicked.connect(lambda checked=False, i=index: self.pages.setCurrentIndex(i))
            nav.addWidget(button)
            page = QWidget()
            page_layout = QVBoxLayout(page)
            title = QLabel(name)
            title.setObjectName("pageTitle")
            page_layout.addWidget(title)
            description = QLabel(
                "Development scaffold — this screen is not connected to live services yet."
            )
            description.setWordWrap(True)
            page_layout.addWidget(description)
            page_layout.addStretch(1)
            self.pages.addWidget(page)
        layout.addLayout(nav)
        layout.addWidget(self.pages, 1)

        self.banner_placeholder = QLabel("FREE PLAN • BANNER AD SLOT (bottom placement)")
        self.banner_placeholder.setObjectName("bannerSlot")
        self.banner_placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.banner_placeholder.setMinimumHeight(54)
        layout.addWidget(self.banner_placeholder)

        self.setCentralWidget(root)
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #101510; color: #e8f5e9; }
            QLabel#brandTitle { color: #39ff78; font-size: 24px; font-weight: 700; }
            QLabel#pageTitle { color: #39ff78; font-size: 20px; font-weight: 600; }
            QPushButton { background: #1d2b20; color: #e8f5e9; border: 1px solid #39ff78;
                          border-radius: 7px; padding: 10px 16px; }
            QPushButton:hover { background: #29452f; }
            QLabel#bannerSlot { background: #17221a; color: #a8d5b1;
                                border: 1px dashed #39ff78; border-radius: 6px; }
        """)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("PHANTOM DOWNLOADER 4.0")
    window = PhantomWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
