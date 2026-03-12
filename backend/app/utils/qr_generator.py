"""
QR Code Generator Utility
Generates QR code PNG images for shipment IDs
"""
import qrcode
import os
import logging
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import logging

logger = logging.getLogger(__name__)

# Folder where QR images are saved — served as static files by FastAPI
QR_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "qrcodes")


def generate_qr_code(shipment_id: str) -> str:
    """
    Generate a QR code image for the given shipment_id.
    Returns the relative path to the saved image: 'qrcodes/TRK1234.png'
    """
    try:
        os.makedirs(QR_FOLDER, exist_ok=True)

        # QR content is just the shipment_id — simple and scannable
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(shipment_id)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        filename = f"{shipment_id}.png"
        save_path = os.path.join(QR_FOLDER, filename)
        img.save(save_path)

        logger.info(f"QR code generated for {shipment_id} at {save_path}")
        return f"qrcodes/{filename}"

    except Exception as e:
        logger.error(f"Failed to generate QR code for {shipment_id}: {e}")
        return ""


def generate_qr_pdf(tracking_id: str, qr_png_path: str) -> str:
    """
    Generate a printable PDF with the QR code.
    Expects qr_png_path as 'qrcodes/TRK1234.png' relative to the FastAPI root,
    which maps to the QR_FOLDER absolute path here.
    """
    try:
        # Full absolute path to the PNG
        png_filename = os.path.basename(qr_png_path)
        full_png_path = os.path.join(QR_FOLDER, png_filename)

        if not os.path.exists(full_png_path):
            raise FileNotFoundError(f"Source QR image not found: {full_png_path}")

        pdf_filename = f"{tracking_id}.pdf"
        full_pdf_path = os.path.join(QR_FOLDER, pdf_filename)

        c = canvas.Canvas(full_pdf_path, pagesize=letter)
        c.setFont("Helvetica-Bold", 18)
        c.drawString(200, 700, f"Tracking ID: {tracking_id}")
        c.drawImage(full_png_path, 200, 500, width=200, height=200)
        c.setFont("Helvetica", 12)
        c.drawString(200, 480, "Scan with Delivery Partner App to Start Delivery")
        c.save()

        logger.info(f"QR PDF generated for {tracking_id} at {full_pdf_path}")
        return full_pdf_path

    except Exception as e:
        logger.error(f"Failed to generate QR PDF for {tracking_id}: {e}")
        return ""

