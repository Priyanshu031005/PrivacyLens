
from PIL import Image
import fitz
from io import BytesIO

def sanitize_image(uploaded_file):

    try:
        image = Image.open(uploaded_file)

        # Create a fresh image without carrying metadata
        clean_image = Image.new(image.mode, image.size)
        clean_image.paste(image)

        output = BytesIO()

        image_format = image.format or "JPEG"

        clean_image.save(
            output,
            format=image_format
        )

        output.seek(0)

        return output.getvalue()

    except Exception as error:
        raise ValueError(f"Image sanitization failed: {error}")

def sanitize_pdf(uploaded_file):

    try:
        pdf_bytes = uploaded_file.getvalue()

        document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        # Remove standard PDF metadata
        empty_metadata = {
            "title": "",
            "author": "",
            "subject": "",
            "keywords": "",
            "creator": "",
            "producer": "",
            "creationDate": "",
            "modDate": "",
            "trapped": ""
        }

        document.set_metadata(empty_metadata)

        # Remove XMP metadata if present
        document.del_xml_metadata()

        # Generate cleaned PDF
        clean_pdf = document.tobytes(
            garbage=4,
            deflate=True,
            clean=True
        )

        document.close()

        return clean_pdf

    except Exception as error:
        raise ValueError(f"PDF sanitization failed: {error}")