#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Main window for the Images to PDF converter application.
"""

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QFileDialog, QListWidget,
                             QMessageBox, QGroupBox, QFormLayout, QSpinBox,
                             QComboBox, QCheckBox, QTabWidget, QSplitter,
                             QListWidgetItem, QProgressBar, QToolBar, QAction)
from PyQt5.QtCore import Qt, QSize, pyqtSignal, QThread
from PyQt5.QtGui import QIcon, QPixmap, QFont

from app.core.converter import PDFConverter
from app.core.worker import ConversionWorker
from app.gui.image_preview import ImagePreviewWidget
from app.gui.pdf_settings import PDFSettingsWidget
from app.utils.file_utils import get_supported_image_formats


class MainWindow(QMainWindow):
    """Main window of the application."""

    def __init__(self):
        super().__init__()
        self.image_files = []
        self.converter = PDFConverter()
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface."""
        # Set window properties
        self.setWindowTitle("Images to PDF Converter")
        self.setMinimumSize(900, 600)

        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Create toolbar
        self.create_toolbar()

        # Create splitter for resizable sections
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)

        # Left panel - File list and controls
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(10, 10, 10, 10)

        # File list section
        file_group = QGroupBox("Image Files")
        file_layout = QVBoxLayout(file_group)

        # File list
        self.file_list = QListWidget()
        self.file_list.setDragDropMode(QListWidget.InternalMove)
        self.file_list.currentRowChanged.connect(self.update_preview)
        file_layout.addWidget(self.file_list)

        # File buttons
        file_buttons_layout = QHBoxLayout()
        self.add_btn = QPushButton("Add Images")
        self.add_btn.clicked.connect(self.add_images)
        self.remove_btn = QPushButton("Remove")
        self.remove_btn.clicked.connect(self.remove_image)
        self.clear_btn = QPushButton("Clear All")
        self.clear_btn.clicked.connect(self.clear_images)

        file_buttons_layout.addWidget(self.add_btn)
        file_buttons_layout.addWidget(self.remove_btn)
        file_buttons_layout.addWidget(self.clear_btn)
        file_layout.addLayout(file_buttons_layout)

        left_layout.addWidget(file_group)

        # PDF Settings
        self.settings_widget = PDFSettingsWidget()
        left_layout.addWidget(self.settings_widget)

        # Convert button
        self.convert_btn = QPushButton("Convert to PDF")
        self.convert_btn.setMinimumHeight(40)
        self.convert_btn.clicked.connect(self.convert_to_pdf)
        left_layout.addWidget(self.convert_btn)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        left_layout.addWidget(self.progress_bar)

        # Right panel - Image preview
        self.preview_widget = ImagePreviewWidget()

        # Add panels to splitter
        splitter.addWidget(left_panel)
        splitter.addWidget(self.preview_widget)
        splitter.setSizes([300, 600])

        # Status bar
        self.statusBar().showMessage("Ready")

    def create_toolbar(self):
        """Create the application toolbar."""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)

        # Add actions
        open_action = QAction("Open Images", self)
        open_action.triggered.connect(self.add_images)
        toolbar.addAction(open_action)

        save_action = QAction("Save PDF", self)
        save_action.triggered.connect(self.convert_to_pdf)
        toolbar.addAction(save_action)

        toolbar.addSeparator()

        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        toolbar.addAction(about_action)

    def add_images(self):
        """Open file dialog to add images."""
        file_filter = "Images ({});;All Files (*)".format(
            " ".join([f"*.{fmt}" for fmt in get_supported_image_formats()]))
        
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Images", "", file_filter)
        
        if files:
            for file_path in files:
                if file_path not in self.image_files:
                    self.image_files.append(file_path)
                    item = QListWidgetItem(file_path.split("/")[-1])
                    item.setData(Qt.UserRole, file_path)
                    self.file_list.addItem(item)
            
            # Select first image if this is the first addition
            if self.file_list.count() > 0 and self.file_list.currentRow() < 0:
                self.file_list.setCurrentRow(0)
            
            self.statusBar().showMessage(f"{len(files)} image(s) added")
            self.update_convert_button()

    def remove_image(self):
        """Remove the selected image from the list."""
        current_row = self.file_list.currentRow()
        if current_row >= 0:
            item = self.file_list.takeItem(current_row)
            file_path = item.data(Qt.UserRole)
            self.image_files.remove(file_path)
            self.update_convert_button()
            self.statusBar().showMessage("Image removed")

    def clear_images(self):
        """Clear all images from the list."""
        self.file_list.clear()
        self.image_files.clear()
        self.preview_widget.clear_preview()
        self.update_convert_button()
        self.statusBar().showMessage("All images cleared")

    def update_preview(self, current_row):
        """Update the image preview when selection changes."""
        if current_row >= 0 and current_row < self.file_list.count():
            item = self.file_list.item(current_row)
            file_path = item.data(Qt.UserRole)
            self.preview_widget.set_image(file_path)

    def update_convert_button(self):
        """Enable or disable convert button based on image list."""
        self.convert_btn.setEnabled(len(self.image_files) > 0)

    def convert_to_pdf(self):
        """Convert the selected images to PDF."""
        if not self.image_files:
            QMessageBox.warning(self, "No Images", 
                               "Please add at least one image to convert.")
            return

        # Get output file path
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Save PDF As", "", "PDF Files (*.pdf);;All Files (*)")
        
        if not output_path:
            return  # User canceled
            
        if not output_path.lower().endswith('.pdf'):
            output_path += '.pdf'

        # Get settings from the settings widget
        settings = self.settings_widget.get_settings()
        
        try:
            # Show progress
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            self.statusBar().showMessage("Converting images to PDF...")
            
            # Disable convert button during conversion
            self.convert_btn.setEnabled(False)
            
            # Create worker thread
            self.thread = QThread()
            self.worker = ConversionWorker(
                self.converter, self.image_files, output_path, settings)
            self.worker.moveToThread(self.thread)
            
            # Connect signals
            self.thread.started.connect(self.worker.convert)
            self.worker.progress_updated.connect(self.update_progress)
            self.worker.conversion_finished.connect(self.conversion_finished)
            self.worker.conversion_error.connect(self.conversion_error)
            
            # Start the thread
            self.thread.start()
                
        except Exception as e:
            self.progress_bar.setVisible(False)
            self.convert_btn.setEnabled(True)
            self.statusBar().showMessage("Error during conversion")
            QMessageBox.critical(
                self, "Conversion Error", 
                f"An error occurred during conversion:\n{str(e)}")

    def update_progress(self, value):
        """Update the progress bar value.
        
        Args:
            value (int): Progress value (0-100)
        """
        self.progress_bar.setValue(value)
    
    def conversion_finished(self, output_path):
        """Handle successful conversion.
        
        Args:
            output_path (str): Path to the created PDF file
        """
        # Clean up thread
        self.thread.quit()
        self.thread.wait()
        
        # Update UI
        self.progress_bar.setVisible(False)
        self.convert_btn.setEnabled(True)
        self.statusBar().showMessage(f"PDF saved successfully to {output_path}")
        
        # Show success message
        QMessageBox.information(
            self, "Conversion Complete", 
            f"PDF has been created successfully at:\n{output_path}")
    
    def conversion_error(self, error_message):
        """Handle conversion error.
        
        Args:
            error_message (str): Error message
        """
        # Clean up thread
        self.thread.quit()
        self.thread.wait()
        
        # Update UI
        self.progress_bar.setVisible(False)
        self.convert_btn.setEnabled(True)
        self.statusBar().showMessage("Error during conversion")
        
        # Show error message
        QMessageBox.critical(
            self, "Conversion Error", 
            f"An error occurred during conversion:\n{error_message}")
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self, "About Images to PDF Converter",
            "<h1>Images to PDF Converter</h1>"
            "<p>A professional application to convert images to PDF with "
            "flexible settings.</p>"
            "<p>Version 1.0</p>"
        )