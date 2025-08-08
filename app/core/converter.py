#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Core PDF converter module for the Images to PDF converter application.
"""

import os
from reportlab.lib.pagesizes import A4, A3, A5, LETTER, LEGAL
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image
import io


class PDFConverter:
    """Class for converting images to PDF with various settings."""

    def __init__(self):
        # Standard page sizes in points (1/72 inch)
        self.page_sizes = {
            "A4": A4,
            "A3": A3,
            "A5": A5,
            "Letter": LETTER,
            "Legal": LEGAL,
            "Custom": None  # Will be set based on settings
        }

    def convert_images_to_pdf(self, image_paths, output_path, settings, progress_callback=None):
        """Convert a list of images to a PDF file with the specified settings.

        Args:
            image_paths (list): List of paths to image files
            output_path (str): Path where the PDF will be saved
            settings (dict): Dictionary containing PDF creation settings
            progress_callback (callable, optional): Function to call with progress updates

        Returns:
            str: Path to the created PDF file

        Raises:
            Exception: If there's an error during conversion
        """
        try:
            # Extract settings
            page_settings = settings["page"]
            image_settings = settings["image"]
            options = settings["options"]

            # Determine page size
            if page_settings["size"] == "Custom":
                page_width = page_settings["width"] * inch
                page_height = page_settings["height"] * inch
                page_size = (page_width, page_height)
            else:
                page_size = self.page_sizes[page_settings["size"]]

            # Adjust for orientation
            if page_settings["orientation"] == "landscape":
                page_size = (page_size[1], page_size[0])  # Swap width and height

            # Create PDF canvas
            c = canvas.Canvas(output_path, pagesize=page_size)

            # Calculate margins
            margin = page_settings["margins"] * inch
            content_width = page_size[0] - 2 * margin
            content_height = page_size[1] - 2 * margin

            # Process each image
            total_images = len(image_paths)
            for i, img_path in enumerate(image_paths):
                # Update progress if callback provided
                if progress_callback:
                    # Calculate progress percentage (0-100)
                    progress = int((i / total_images) * 100)
                    progress_callback(progress)
                # Open image with PIL
                img = Image.open(img_path)

                # Auto-rotate based on EXIF data if enabled
                if options["auto_rotate"]:
                    try:
                        # Check if image has EXIF data
                        if hasattr(img, '_getexif') and img._getexif() is not None:
                            exif = dict(img._getexif().items())
                            # EXIF orientation tag
                            if 274 in exif:  # 274 is the orientation tag ID
                                orientation = exif[274]
                                if orientation == 3:
                                    img = img.rotate(180, expand=True)
                                elif orientation == 6:
                                    img = img.rotate(270, expand=True)
                                elif orientation == 8:
                                    img = img.rotate(90, expand=True)
                    except (AttributeError, KeyError, IndexError):
                        # If there's any error reading EXIF, just continue
                        pass

                # Get image dimensions
                img_width, img_height = img.size

                # Calculate scaling based on settings
                scale_factor = 1.0
                if image_settings["scaling"] == "Fit to page":
                    # Scale to fit within content area while preserving aspect ratio
                    width_ratio = content_width / img_width
                    height_ratio = content_height / img_height
                    scale_factor = min(width_ratio, height_ratio)
                    if not options["preserve_ratio"]:
                        # Use different scale factors for width and height
                        width_scale = width_ratio
                        height_scale = height_ratio
                elif image_settings["scaling"] == "Stretch to page":
                    # Stretch to fill content area
                    width_scale = content_width / img_width
                    height_scale = content_height / img_height
                    scale_factor = None  # Not used for stretch
                elif image_settings["scaling"] == "Custom scale":
                    # Use custom scale percentage
                    scale_factor = image_settings["scale_percent"] / 100.0
                    width_scale = scale_factor
                    height_scale = scale_factor
                else:  # "Original size"
                    scale_factor = 1.0
                    width_scale = 1.0
                    height_scale = 1.0

                # Calculate final image dimensions
                if image_settings["scaling"] == "Stretch to page":
                    final_width = content_width
                    final_height = content_height
                else:
                    if scale_factor is not None:
                        final_width = img_width * scale_factor
                        final_height = img_height * scale_factor
                    else:
                        final_width = img_width * width_scale
                        final_height = img_height * height_scale

                # Calculate position based on alignment
                alignment = image_settings["alignment"]
                if alignment == "center":
                    x = margin + (content_width - final_width) / 2
                    y = margin + (content_height - final_height) / 2
                elif alignment == "top_left":
                    x = margin
                    y = page_size[1] - margin - final_height
                elif alignment == "top_right":
                    x = page_size[0] - margin - final_width
                    y = page_size[1] - margin - final_height
                elif alignment == "bottom_left":
                    x = margin
                    y = margin
                elif alignment == "bottom_right":
                    x = page_size[0] - margin - final_width
                    y = margin
                else:  # Default to center
                    x = margin + (content_width - final_width) / 2
                    y = margin + (content_height - final_height) / 2

                # Convert PIL image to format ReportLab can use
                img_bytes = io.BytesIO()
                img.save(img_bytes, format='PNG')
                img_bytes.seek(0)
                img_reader = ImageReader(img_bytes)

                # Draw image on canvas
                c.drawImage(
                    img_reader,
                    x, y,
                    width=final_width,
                    height=final_height,
                    preserveAspectRatio=options["preserve_ratio"]
                )

                # Add page number if enabled
                if options["page_numbers"]:
                    c.setFont("Helvetica", 9)
                    c.drawString(
                        page_size[0] / 2,
                        margin / 2,
                        f"Page {i + 1} of {len(image_paths)}"
                    )

                # Start a new page if not the last image
                if i < len(image_paths) - 1 and options["one_image_per_page"]:
                    c.showPage()

            # Save the PDF
            c.save()
            
            # Final progress update
            if progress_callback:
                progress_callback(100)
                
            return output_path

        except Exception as e:
            # Re-raise the exception with more context
            raise Exception(f"Error converting images to PDF: {str(e)}")