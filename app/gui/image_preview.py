#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Image preview widget for the Images to PDF converter application.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QLabel, QScrollArea,
                             QSizePolicy, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QImage


class ImagePreviewWidget(QWidget):
    """Widget for displaying image previews."""

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface."""
        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        # Title
        title_label = QLabel("Image Preview")
        title_label.setAlignment(Qt.AlignCenter)
        font = title_label.font()
        font.setBold(True)
        font.setPointSize(12)
        title_label.setFont(font)
        layout.addWidget(title_label)

        # Scroll area for image
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        layout.addWidget(scroll_area)

        # Container for the image
        self.image_container = QWidget()
        self.image_container.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Expanding)
        scroll_area.setWidget(self.image_container)

        # Layout for the image container
        self.image_layout = QVBoxLayout(self.image_container)
        self.image_layout.setAlignment(Qt.AlignCenter)

        # Image label
        self.image_label = QLabel("No image selected")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMinimumSize(300, 300)
        self.image_label.setStyleSheet(
            "background-color: #f0f0f0; border: 1px solid #ddd;")
        self.image_layout.addWidget(self.image_label)

        # Info label
        self.info_label = QLabel()
        self.info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.info_label)

    def set_image(self, image_path):
        """Set the image to display.

        Args:
            image_path (str): Path to the image file
        """
        try:
            # Load image
            pixmap = QPixmap(image_path)
            if pixmap.isNull():
                self.clear_preview()
                self.image_label.setText("Failed to load image")
                return

            # Get image info
            image = QImage(image_path)
            width = image.width()
            height = image.height()
            depth = image.depth()
            format_str = image.format()

            # Set image to label with scaling
            self.image_label.setPixmap(
                pixmap.scaled(
                    self.image_label.width(),
                    self.image_label.height(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
            )

            # Update info label
            self.info_label.setText(
                f"Size: {width}x{height} pixels | "
                f"Depth: {depth} bits | Format: {format_str}")

        except Exception as e:
            self.clear_preview()
            self.image_label.setText(f"Error loading image: {str(e)}")

    def clear_preview(self):
        """Clear the image preview."""
        self.image_label.clear()
        self.image_label.setText("No image selected")
        self.info_label.clear()

    def resizeEvent(self, event):
        """Handle resize events to scale the image appropriately."""
        super().resizeEvent(event)
        # If we have a pixmap, rescale it
        if not self.image_label.pixmap() or self.image_label.pixmap().isNull():
            return

        # Get the original pixmap from the label
        current_pixmap = self.image_label.pixmap()
        if current_pixmap:
            # Rescale it to fit the new size
            self.image_label.setPixmap(
                current_pixmap.scaled(
                    self.image_label.width(),
                    self.image_label.height(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
            )