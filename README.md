# AnyToPDF

AnyToPDF is a lightweight web application that converts supported image and document files into PDF files through a simple browser interface.

## Overview

The project provides one upload-and-convert workflow for several common file types. A user selects or drags a file into the web page, the Flask backend processes it using the appropriate conversion method, and the browser offers the resulting PDF for download.

## Features

- Browser-based file selection and drag-and-drop upload.
- Image-to-PDF conversion using Pillow.
- Word-processing, spreadsheet, presentation and HTML conversion through LibreOffice.
- Plain-text and code-like file conversion using ReportLab.
- Existing PDF files are returned unchanged.
- Download the generated PDF and convert another file without reloading the page.
- 25 MB maximum upload size.

## Supported file types

| Category | Extensions | Conversion method |
|---|---|---|
| Images | `.png`, `.jpg`, `.jpeg`, `.bmp`, `.gif`, `.tiff`, `.tif`, `.webp`, `.ico` | Pillow |
| Word-processing documents | `.doc`, `.docx`, `.odt`, `.rtf` | LibreOffice |
| Spreadsheets | `.xls`, `.xlsx`, `.ods` | LibreOffice |
| Presentations | `.ppt`, `.pptx`, `.odp` | LibreOffice |
| Web documents | `.html`, `.htm` | LibreOffice |
| Text and code files | Unknown extensions containing readable text (UTF-8 decoded with replacement) | ReportLab |
| PDF | `.pdf` | Passed through unchanged |

**Important:** LibreOffice is a separate system application. It must be installed and available on the machine running AnyToPDF for the office-document and HTML conversions. Installing the Python requirements alone does not install LibreOffice.

The text-to-PDF implementation uses ReportLab's built-in Courier font and replaces characters that are not supported by its Latin-1 encoding.

## Technologies

- Python
- Flask
- Pillow
- ReportLab
- LibreOffice (external application for office and HTML conversions)
- HTML, CSS and JavaScript

## Project structure

```text
AnyToPDF/
├── app.py
├── index.html
├── requirements.txt
├── README.md
├── .gitignore
└── static/
    └── bg.png
```

## Requirements

- Python 3.10 or newer (recommended).
- pip.
- LibreOffice for `.doc`, `.docx`, `.odt`, `.rtf`, `.xls`, `.xlsx`, `.ods`, `.ppt`, `.pptx`, `.odp`, `.html` and `.htm` conversions.

## Installation

### 1. Get the project

Download or clone this repository, then open a terminal in the `AnyToPDF` project directory.

### 2. Create a virtual environment

**Windows (PowerShell):**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Install LibreOffice (if needed)

Install LibreOffice from the official website: https://www.libreoffice.org/

Make sure the `soffice` executable is available on your system PATH. On Windows, the application also checks the standard Program Files installation locations.

## Run the application

From the project directory, run:

```bash
python app.py
```

Open this address in your browser:

```text
http://127.0.0.1:8000
```

Select or drag a supported file into the upload area, choose **Convert**, and download the generated PDF.

Stop the development server with `Ctrl+C` in the terminal.

## Notes and limitations

- The application processes one uploaded file per conversion request.
- The maximum request upload size is 25 MB.
- Audio, video, archives and executable/program files are not supported.
- Some file formats may require additional LibreOffice filters or may not convert perfectly depending on their contents.
- Existing PDF files are passed through; they are not edited or optimized.
- The app is configured with Flask debug mode disabled. For public deployment, use a production WSGI server and configure appropriate hosting/security controls.

## Screenshots

Screenshots have not been included in this repository yet. Add genuine screenshots of the running application here when available.

Suggested filenames:

```text
screenshots/
├── home.png
└── conversion-result.png
```

## Possible future improvements

- Add automated tests for supported conversion paths.
- Add clearer file-type guidance and validation in the upload interface.
- Add batch conversion and multi-image PDF creation.
- Add configurable page size and image orientation.
- Add a production deployment configuration.

These are ideas for future work and are not currently implemented.

## Author

Created by **[Your Name]**.

Update this section with your preferred name and profile links before publishing the repository.
