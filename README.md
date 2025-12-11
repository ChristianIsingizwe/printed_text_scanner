# Printed Text Scanner GUI (PyQt5 + PyTesseract)

## Overview

This project is a **Printed Text Scanner** created as part of:

**Week 13 – Assignment 2: AI Without ML – Printed Text Scanner GUI**

The application provides a graphical interface (GUI) that allows users to:

- Load an image from disk
- Use a **live camera feed**
- **Capture a frame** from the webcam
- Select a **Region of Interest (ROI)**
- Run **PyTesseract OCR**
- Display the extracted text
- Show a **visual overlay** on the original image

This assignment demonstrates how classical OCR works (no machine learning models required).

---

## Features

### ✔ Graphical User Interface (PyQt5)

Includes buttons, text output area, and an image preview window.

### ✔ Load or Capture Image

Users can:

- Open an image from their computer
- Stream live webcam input
- Capture a frame to run OCR on

### ✔ Region of Interest (ROI)

Users can draw a rectangle directly on the image to limit OCR to a specific area.

### ✔ OCR with PyTesseract

Extracts printed text with preprocessing such as:

- Grayscale
- Gaussian Blur
- Adaptive Thresholding

### ✔ Overlay Preview

Detected text boxes and recognized strings can be visualized on top of the image.

---

## Requirements

### Python Dependencies

Install the following:

```
pip install opencv-python pillow pytesseract pyqt5
```

### Tesseract OCR Installation

You MUST install Tesseract on your system:

- **Windows:**  
  Download installer: https://github.com/tesseract-ocr/tesseract  
  Add Tesseract to PATH.

- **Linux (Ubuntu/Debian):**

```
sudo apt install tesseract-ocr
```

- **macOS:**

```
brew install tesseract
```

---

## How to Run the App

1. Clone this repository:

```
git clone <your-repository-url>
```

2. Navigate into the folder:

```
cd printed-text-scanner
```

3. Run the Python script:

```
python main.py
```

---

## How to Use the Application

### 1. Load or Capture Image

- Click **Load Image** to select a picture
- OR click **Start Camera** to activate your webcam
- Press **Capture Frame** to freeze the frame for processing

### 2. Select ROI

- Click and drag your mouse over the preview to draw a rectangle
- The red dashed box shows the saved ROI

### 3. Run OCR

- Click **Run OCR**
- Extracted text will appear in the right-side text area

### 4. Save Overlay (Optional)

- Saves the visual overlay (with drawn boxes) to a PNG file

---

## Demonstration Video (Required for Submission)

Your submission video should show:

- The GUI running
- Loading or capturing an image
- Selecting ROI
- Running OCR
- Extracted text displayed in the app

Video length: **20–40 seconds**

---

## Repository Contents

Your GitHub repository should include:

```
main.py
README.md (this file)
```

---

## Notes

This project focuses on classical OCR techniques as part of the **AI Without ML** module.  
Ensure your Tesseract installation works correctly, otherwise OCR will fail.
