#!/usr/bin/env python3
"""Entry point for Neon Drift Arena.

Run with:  python main.py
"""
from __future__ import annotations

import logging
import sys

from PySide6.QtWidgets import QApplication

from game.app import MainWindow
from game.config import APP_NAME, ORG_NAME


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(name)s: %(message)s")

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORG_NAME)

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
