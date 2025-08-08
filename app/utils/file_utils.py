#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Utility functions for file operations in the Images to PDF converter application.
"""

import os
import sys
from PIL import Image


def get_supported_image_formats():
    """Get a list of supported image file extensions.

    Returns:
        list: List of supported image file extensions
    """
    # Common image formats supported by PIL
    formats = [
        "jpg", "jpeg", "png", "bmp", "gif", "tiff", "tif", "webp"
    ]
    return formats


def is_valid_image(file_path):
    """Check if a file is a valid image that can be processed.

    Args:
        file_path (str): Path to the file to check

    Returns:
        bool: True if the file is a valid image, False otherwise
    """
    try:
        # Check if file exists
        if not os.path.isfile(file_path):
            return False

        # Check file extension
        ext = os.path.splitext(file_path)[1].lower().lstrip('.')
        if ext not in get_supported_image_formats():
            return False

        # Try to open the image with PIL
        with Image.open(file_path) as img:
            img.verify()  # Verify it's an image
        return True
    except Exception:
        return False


def get_image_info(file_path):
    """Get information about an image file.

    Args:
        file_path (str): Path to the image file

    Returns:
        dict: Dictionary containing image information

    Raises:
        Exception: If there's an error reading the image
    """
    try:
        with Image.open(file_path) as img:
            info = {
                "width": img.width,
                "height": img.height,
                "format": img.format,
                "mode": img.mode,
                "size": os.path.getsize(file_path),
                "filename": os.path.basename(file_path)
            }

            # Try to get EXIF data if available
            if hasattr(img, '_getexif') and img._getexif() is not None:
                exif = img._getexif()
                if exif:
                    info["exif"] = {}
                    # Extract some common EXIF tags
                    exif_tags = {
                        271: "camera_make",
                        272: "camera_model",
                        306: "date_time",
                        36867: "date_time_original",
                        34855: "iso",
                        37378: "aperture",
                        37377: "shutter_speed",
                        37386: "focal_length",
                        274: "orientation"
                    }
                    for tag_id, tag_name in exif_tags.items():
                        if tag_id in exif:
                            info["exif"][tag_name] = exif[tag_id]

            return info
    except Exception as e:
        raise Exception(f"Error reading image information: {str(e)}")


def format_file_size(size_bytes):
    """Format file size in a human-readable format.

    Args:
        size_bytes (int): File size in bytes

    Returns:
        str: Formatted file size
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"