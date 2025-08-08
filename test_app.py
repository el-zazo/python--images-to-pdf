#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test script for the Images to PDF converter application.
"""

import sys
from PyQt5.QtWidgets import QApplication

from app.gui.main_window import MainWindow


def main():
    """Main function to start the application for testing."""
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()