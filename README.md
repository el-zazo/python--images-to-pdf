# Images to PDF Converter

A professional GUI application for converting images to PDF with flexible settings and real-time progress tracking.

## Features

- Convert multiple images to a single PDF file
- Drag and drop to reorder images
- Preview images before conversion
- Real-time progress tracking during conversion
- Background processing (non-blocking UI)
- Flexible PDF settings:
  - Page size (A4, A3, A5, Letter, Legal, or Custom)
  - Page orientation (Portrait or Landscape)
  - Margins
  - Image quality
  - Image scaling options
  - Image alignment
  - Auto-rotation based on EXIF data
  - Page numbering

## Requirements

- Python 3.6 or higher
- PyQt5
- ReportLab
- Pillow (PIL)

## Installation

1. Clone this repository or download the source code

2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the application with:

```bash
python main.py
```

### Basic Workflow

1. Click "Add Images" to select images to convert
2. Reorder images by dragging them in the list
3. Configure PDF settings in the settings panel
4. Click "Convert to PDF" to create the PDF file
5. Choose a location to save the PDF

## PDF Settings

### Page Settings

- **Page Size**: Choose from standard sizes or set a custom size
- **Orientation**: Portrait or Landscape
- **Margins**: Set the margin size in inches

### Image Settings

- **Image Quality**: Set the quality percentage for images in the PDF
- **Image Scaling**: Choose how images are scaled in the PDF
  - Fit to page: Scale to fit within the page while preserving aspect ratio
  - Stretch to page: Stretch to fill the entire page
  - Original size: Use the original image size
  - Custom scale: Set a custom scale percentage
- **Alignment**: Choose how images are aligned on the page

### Options

- **Auto-rotate**: Automatically rotate images based on EXIF data
- **Preserve aspect ratio**: Maintain the original aspect ratio of images
- **One image per page**: Place each image on a separate page
- **Add page numbers**: Add page numbers to the PDF

## License

ISC
