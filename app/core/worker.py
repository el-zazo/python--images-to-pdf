#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Worker thread implementation for background processing.
"""

from PyQt5.QtCore import QObject, pyqtSignal, pyqtSlot


class ConversionWorker(QObject):
    """Worker class for handling PDF conversion in a separate thread."""
    
    # Define signals
    progress_updated = pyqtSignal(int)
    conversion_finished = pyqtSignal(str)
    conversion_error = pyqtSignal(str)
    
    def __init__(self, converter, image_files, output_path, settings):
        super().__init__()
        self.converter = converter
        self.image_files = image_files
        self.output_path = output_path
        self.settings = settings
        self.is_cancelled = False
    
    @pyqtSlot()
    def convert(self):
        """Perform the conversion process in a separate thread."""
        try:
            # Extract settings
            page_settings = self.settings["page"]
            image_settings = self.settings["image"]
            options = self.settings["options"]
            
            # Call the converter with progress updates
            result = self.converter.convert_images_to_pdf(
                self.image_files, 
                self.output_path, 
                self.settings,
                progress_callback=self.update_progress
            )
            
            # Emit finished signal with the result
            if not self.is_cancelled:
                self.conversion_finished.emit(result)
                
        except Exception as e:
            # Emit error signal
            self.conversion_error.emit(str(e))
    
    def update_progress(self, value):
        """Update the progress value.
        
        Args:
            value (int): Progress value (0-100)
        """
        if not self.is_cancelled:
            self.progress_updated.emit(value)
    
    def cancel(self):
        """Cancel the conversion process."""
        self.is_cancelled = True