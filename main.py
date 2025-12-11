# Enhanced OCR GUI with improved ROI handling and preprocessing
# (Full updated script)

import sys
import os
import cv2
import numpy as np
from PIL import Image
import pytesseract

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QPushButton, QLabel,
    QTextEdit, QFileDialog, QHBoxLayout, QVBoxLayout,
    QWidget, QMessageBox, QFrame
)
from PyQt5.QtGui import QPixmap, QImage, QPainter, QColor, QPen
from PyQt5.QtCore import Qt, QTimer, QRect


#############################################
# LABEL WITH ROI SELECTION + ACCURATE SCALING
#############################################
class ImageLabel(QLabel):
    """QLabel that allows drawing an ROI rectangle accurately."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.Box)
        self.pix = None
        self.start_pos = None
        self.end_pos = None
        self._drawing = False
        self.roi_rect = None
        self.scaled_pixmap = None
        self.offset_x = 0
        self.offset_y = 0
        self.scale_factor = 1.0

    def setPixmap(self, pm):
        self.pix = pm
        self._update_scaled()
        super().setPixmap(self.scaled_pixmap)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_scaled()

    def _update_scaled(self):
        if self.pix:
            label_w, label_h = self.width(), self.height()
            img_w, img_h = self.pix.width(), self.pix.height()

            scale = min(label_w / img_w, label_h / img_h)
            self.scale_factor = scale

            new_w = int(img_w * scale)
            new_h = int(img_h * scale)

            self.scaled_pixmap = self.pix.scaled(new_w, new_h, Qt.KeepAspectRatio, Qt.SmoothTransformation)

            self.offset_x = (label_w - new_w) // 2
            self.offset_y = (label_h - new_h) // 2

            self.update()

    ###########################################
    # Mouse Events
    ###########################################
    def mousePressEvent(self, event):
        if self.pix is None:
            return
        if event.button() == Qt.LeftButton:
            x = event.x() - self.offset_x
            y = event.y() - self.offset_y

            if x < 0 or y < 0 or x > self.scaled_pixmap.width() or y > self.scaled_pixmap.height():
                return

            self._drawing = True
            self.start_pos = event.pos()
            self.end_pos = self.start_pos
            self.update()

    def mouseMoveEvent(self, event):
        if self._drawing:
            self.end_pos = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._drawing:
            self._drawing = False
            self.end_pos = event.pos()
            self._compute_roi()
            self.update()

    ###########################################
    # ROI Conversion (Display → Image)
    ###########################################
    def _compute_roi(self):
        if not self.pix or not self.start_pos or not self.end_pos:
            return

        sx = self.start_pos.x() - self.offset_x
        sy = self.start_pos.y() - self.offset_y
        ex = self.end_pos.x() - self.offset_x
        ey = self.end_pos.y() - self.offset_y

        sx, sy, ex, ey = int(sx), int(sy), int(ex), int(ey)

        r = QRect(sx, sy, ex - sx, ey - sy).normalized()

        ix = int(r.x() / self.scale_factor)
        iy = int(r.y() / self.scale_factor)
        iw = int(r.width() / self.scale_factor)
        ih = int(r.height() / self.scale_factor)

        iw = max(1, iw)
        ih = max(1, ih)

        img_w, img_h = self.pix.width(), self.pix.height()

        ix = max(0, min(ix, img_w - 1))
        iy = max(0, min(iy, img_h - 1))
        iw = min(iw, img_w - ix)
        ih = min(ih, img_h - iy)

        self.roi_rect = (ix, iy, iw, ih)

    ###########################################
    # Paint Event
    ###########################################
    def paintEvent(self, event):
        super().paintEvent(event)

        painter = QPainter(self)

        if self.scaled_pixmap:
            painter.drawPixmap(self.offset_x, self.offset_y, self.scaled_pixmap)

        # Live drawing
        if self._drawing and self.start_pos and self.end_pos:
            painter.setPen(QPen(QColor(0, 255, 0), 2))
            r = QRect(self.start_pos, self.end_pos).normalized()
            painter.drawRect(r)

        # Saved ROI
        if self.roi_rect:
            painter.setPen(QPen(QColor(255, 0, 0), 2, Qt.DashLine))
            x, y, w, h = self.roi_rect
            dx = int(x * self.scale_factor) + self.offset_x
            dy = int(y * self.scale_factor) + self.offset_y
            dw = int(w * self.scale_factor)
            dh = int(h * self.scale_factor)
            painter.drawRect(dx, dy, dw, dh)


#############################################
# MAIN OCR APPLICATION
#############################################
class OCRApp(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Advanced Printed Text Scanner (PyTesseract + PyQt5)")

        self.image = None
        self.capture = None
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_frame)

        self.image_label = ImageLabel()
        self.image_label.setFixedSize(700, 520)

        # Buttons
        load_btn = QPushButton("Load Image")
        load_btn.clicked.connect(self.load_image)

        start_cam = QPushButton("Start Camera")
        start_cam.clicked.connect(self.start_camera)

        stop_cam = QPushButton("Stop Camera")
        stop_cam.clicked.connect(self.stop_camera)

        capture_btn = QPushButton("Capture Frame")
        capture_btn.clicked.connect(self.capture_frame)

        ocr_btn = QPushButton("Run OCR")
        ocr_btn.clicked.connect(self.run_ocr)

        clear_btn = QPushButton("Clear ROI")
        clear_btn.clicked.connect(self.clear_roi)

        save_btn = QPushButton("Save Overlay")
        save_btn.clicked.connect(self.save_overlay)

        # Buttons layout
        row = QHBoxLayout()
        for b in [load_btn, start_cam, stop_cam, capture_btn, ocr_btn, clear_btn, save_btn]:
            row.addWidget(b)

        self.text_area = QTextEdit()
        self.text_area.setPlaceholderText("Extracted text will appear here...")

        left = QVBoxLayout()
        left.addWidget(self.image_label)
        left.addLayout(row)

        main = QHBoxLayout()
        main.addLayout(left)
        main.addWidget(self.text_area)

        wrapper = QWidget()
        wrapper.setLayout(main)
        self.setCentralWidget(wrapper)

    #############################################
    # IMAGE LOADING
    #############################################
    def load_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Image", "", "Images (*.png *.jpeg *.jpg *.bmp)")
        if not path:
            return

        bgr = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)
        if bgr is None:
            QMessageBox.warning(self, "Error", "Could not load image.")
            return

        self.image = bgr
        self._display(self.image)

    #############################################
    # CAMERA
    #############################################
    def start_camera(self):
        self.capture = cv2.VideoCapture(0)
        if not self.capture.isOpened():
            QMessageBox.warning(self, "Camera", "Could not access camera.")
            return
        self.timer.start(30)

    def stop_camera(self):
        if self.timer.isActive():
            self.timer.stop()
        if self.capture:
            self.capture.release()
            self.capture = None

    def _update_frame(self):
        ret, frame = self.capture.read()
        if ret:
            self.image = frame
            self._display(self.image)

    def capture_frame(self):
        if self.image is None:
            QMessageBox.information(self, "Info", "No frame available.")
            return
        QMessageBox.information(self, "Captured", "Frame captured. Now select ROI and run OCR.")

    #############################################
    # DISPLAY
    #############################################
    def _display(self, bgr):
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, w * ch, QImage.Format_RGB888)
        pix = QPixmap.fromImage(qimg)
        self.image_label.setPixmap(pix)

    #############################################
    # OCR
    #############################################
    def run_ocr(self):
        if self.image is None:
            QMessageBox.information(self, "Info", "Load or capture an image first.")
            return

        roi = self.image_label.roi_rect
        target = self.image if roi is None else self.image[roi[1]:roi[1]+roi[3], roi[0]:roi[0]+roi[2]]

        if target.size == 0:
            QMessageBox.warning(self, "Error", "Invalid ROI.")
            return

        # Strong preprocessing
        gray = cv2.cvtColor(target, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
        gray = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                     cv2.THRESH_BINARY, 31, 15)

        pil_img = Image.fromarray(gray)
        config = "--oem 3 --psm 6"

        try:
            data = pytesseract.image_to_data(pil_img, output_type=pytesseract.Output.DICT, config=config)
            text = pytesseract.image_to_string(pil_img, config=config)
        except Exception as e:
            QMessageBox.critical(self, "Tesseract Error", str(e))
            return

        self.text_area.setPlainText(text.strip())

    #############################################
    # UTILITY
    #############################################
    def clear_roi(self):
        self.image_label.roi_rect = None
        self.image_label.update()

    def save_overlay(self):
        if self.image is None:
            QMessageBox.information(self, "Info", "Nothing to save.")
            return

        path, _ = QFileDialog.getSaveFileName(self, "Save Image", "", "PNG (*.png)")
        if not path:
            return

        cv2.imwrite(path, self.image)
        QMessageBox.information(self, "Saved", f"Saved to {path}")


#############################################
# MAIN
#############################################
if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = OCRApp()
    w.show()
    sys.exit(app.exec_())
