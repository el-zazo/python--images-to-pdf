#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
PDF settings widget for the Images to PDF converter application.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QGroupBox, QFormLayout,
                             QComboBox, QSpinBox, QCheckBox, QDoubleSpinBox,
                             QLabel, QHBoxLayout, QRadioButton, QButtonGroup,
                             QTabWidget, QSizePolicy)
from PyQt5.QtCore import Qt


class PDFSettingsWidget(QWidget):
    """Widget for configuring PDF creation settings."""

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface."""
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Create settings group box
        settings_group = QGroupBox("PDF Settings")
        settings_layout = QVBoxLayout(settings_group)

        # Create tabs for different settings categories
        tabs = QTabWidget()
        tabs.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)

        # Page tab
        page_tab = QWidget()
        page_layout = QFormLayout(page_tab)

        # Page size
        self.page_size_combo = QComboBox()
        self.page_size_combo.addItems([
            "A4", "A3", "A5", "Letter", "Legal", "Custom"
        ])
        self.page_size_combo.currentTextChanged.connect(self.on_page_size_changed)
        page_layout.addRow("Page Size:", self.page_size_combo)

        # Custom page size (initially hidden)
        self.custom_size_widget = QWidget()
        custom_size_layout = QFormLayout(self.custom_size_widget)
        custom_size_layout.setContentsMargins(0, 0, 0, 0)

        self.width_spin = QDoubleSpinBox()
        self.width_spin.setRange(1, 100)
        self.width_spin.setValue(8.27)  # A4 width in inches
        self.width_spin.setSuffix(" in")
        custom_size_layout.addRow("Width:", self.width_spin)

        self.height_spin = QDoubleSpinBox()
        self.height_spin.setRange(1, 100)
        self.height_spin.setValue(11.69)  # A4 height in inches
        self.height_spin.setSuffix(" in")
        custom_size_layout.addRow("Height:", self.height_spin)

        self.custom_size_widget.setVisible(False)
        page_layout.addRow("", self.custom_size_widget)

        # Page orientation
        orientation_widget = QWidget()
        orientation_layout = QHBoxLayout(orientation_widget)
        orientation_layout.setContentsMargins(0, 0, 0, 0)

        self.orientation_group = QButtonGroup(self)
        self.portrait_radio = QRadioButton("Portrait")
        self.landscape_radio = QRadioButton("Landscape")
        self.portrait_radio.setChecked(True)

        self.orientation_group.addButton(self.portrait_radio)
        self.orientation_group.addButton(self.landscape_radio)

        orientation_layout.addWidget(self.portrait_radio)
        orientation_layout.addWidget(self.landscape_radio)

        page_layout.addRow("Orientation:", orientation_widget)

        # Margins
        self.margins_spin = QDoubleSpinBox()
        self.margins_spin.setRange(0, 2)
        self.margins_spin.setValue(0.5)
        self.margins_spin.setSingleStep(0.1)
        self.margins_spin.setSuffix(" in")
        page_layout.addRow("Margins:", self.margins_spin)

        # Image tab
        image_tab = QWidget()
        image_layout = QFormLayout(image_tab)

        # Image quality
        self.quality_spin = QSpinBox()
        self.quality_spin.setRange(1, 100)
        self.quality_spin.setValue(90)
        self.quality_spin.setSuffix("%")
        image_layout.addRow("Image Quality:", self.quality_spin)

        # Image scaling
        self.scaling_combo = QComboBox()
        self.scaling_combo.addItems([
            "Fit to page", "Stretch to page", "Original size", "Custom scale"
        ])
        self.scaling_combo.currentTextChanged.connect(self.on_scaling_changed)
        image_layout.addRow("Image Scaling:", self.scaling_combo)

        # Custom scale (initially hidden)
        self.custom_scale_widget = QWidget()
        custom_scale_layout = QFormLayout(self.custom_scale_widget)
        custom_scale_layout.setContentsMargins(0, 0, 0, 0)

        self.scale_spin = QSpinBox()
        self.scale_spin.setRange(10, 200)
        self.scale_spin.setValue(100)
        self.scale_spin.setSuffix("%")
        custom_scale_layout.addRow("Scale:", self.scale_spin)

        self.custom_scale_widget.setVisible(False)
        image_layout.addRow("", self.custom_scale_widget)

        # Image alignment
        self.alignment_combo = QComboBox()
        self.alignment_combo.addItems([
            "Center", "Top Left", "Top Right", "Bottom Left", "Bottom Right"
        ])
        image_layout.addRow("Alignment:", self.alignment_combo)

        # Options tab
        options_tab = QWidget()
        options_layout = QFormLayout(options_tab)

        # Auto-rotate
        self.auto_rotate_check = QCheckBox("Auto-rotate images to fit page")
        self.auto_rotate_check.setChecked(True)
        options_layout.addRow("", self.auto_rotate_check)

        # Preserve aspect ratio
        self.preserve_ratio_check = QCheckBox("Preserve aspect ratio")
        self.preserve_ratio_check.setChecked(True)
        options_layout.addRow("", self.preserve_ratio_check)

        # One image per page
        self.one_image_page_check = QCheckBox("One image per page")
        self.one_image_page_check.setChecked(True)
        options_layout.addRow("", self.one_image_page_check)

        # Add page numbers
        self.page_numbers_check = QCheckBox("Add page numbers")
        self.page_numbers_check.setChecked(False)
        options_layout.addRow("", self.page_numbers_check)

        # Add tabs to tab widget
        tabs.addTab(page_tab, "Page")
        tabs.addTab(image_tab, "Image")
        tabs.addTab(options_tab, "Options")

        # Add tab widget to layout
        settings_layout.addWidget(tabs)

        # Add settings group to main layout
        main_layout.addWidget(settings_group)

    def on_page_size_changed(self, size):
        """Handle page size combo box changes.

        Args:
            size (str): Selected page size
        """
        self.custom_size_widget.setVisible(size == "Custom")

    def on_scaling_changed(self, scaling):
        """Handle scaling combo box changes.

        Args:
            scaling (str): Selected scaling option
        """
        self.custom_scale_widget.setVisible(scaling == "Custom scale")

    def get_settings(self):
        """Get the current PDF settings.

        Returns:
            dict: Dictionary containing all PDF settings
        """
        # Determine page size
        page_size = self.page_size_combo.currentText()
        if page_size == "Custom":
            page_width = self.width_spin.value()
            page_height = self.height_spin.value()
        else:
            # Default sizes in inches
            size_map = {
                "A4": (8.27, 11.69),
                "A3": (11.69, 16.54),
                "A5": (5.83, 8.27),
                "Letter": (8.5, 11),
                "Legal": (8.5, 14)
            }
            page_width, page_height = size_map.get(page_size, (8.27, 11.69))

        # Swap dimensions if landscape
        orientation = "portrait" if self.portrait_radio.isChecked() else "landscape"
        if orientation == "landscape":
            page_width, page_height = page_height, page_width

        # Get scaling settings
        scaling = self.scaling_combo.currentText()
        scale_percent = self.scale_spin.value() if scaling == "Custom scale" else 100

        # Compile all settings
        settings = {
            "page": {
                "size": page_size,
                "width": page_width,
                "height": page_height,
                "orientation": orientation,
                "margins": self.margins_spin.value()
            },
            "image": {
                "quality": self.quality_spin.value(),
                "scaling": scaling,
                "scale_percent": scale_percent,
                "alignment": self.alignment_combo.currentText().lower().replace(" ", "_")
            },
            "options": {
                "auto_rotate": self.auto_rotate_check.isChecked(),
                "preserve_ratio": self.preserve_ratio_check.isChecked(),
                "one_image_per_page": self.one_image_page_check.isChecked(),
                "page_numbers": self.page_numbers_check.isChecked()
            }
        }

        return settings