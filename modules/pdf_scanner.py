
import fitz


def extract_pdf_metadata(uploaded_file):
    """
    Extract metadata from an uploaded PDF document.
    """

    metadata = {}

    try:
        pdf_bytes = uploaded_file.getvalue()

        # Open PDF from uploaded bytes
        document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        # Extract document metadata
        pdf_metadata = document.metadata

        metadata["File Type"] = "PDF"
        metadata["Number of Pages"] = len(document)

        metadata["Title"] = pdf_metadata.get("title") or "Not available"
        metadata["Author"] = pdf_metadata.get("author") or "Not available"
        metadata["Subject"] = pdf_metadata.get("subject") or "Not available"
        metadata["Creator"] = pdf_metadata.get("creator") or "Not available"
        metadata["Producer"] = pdf_metadata.get("producer") or "Not available"
        metadata["Creation Date"] = pdf_metadata.get("creationDate") or "Not available"
        metadata["Modification Date"] = pdf_metadata.get("modDate") or "Not available"
        metadata["PDF Format"] = pdf_metadata.get("format") or "Not available"
        metadata["Encryption"] = document.is_encrypted

        document.close()

        return metadata

    except Exception as error:
        return {"Error": str(error)}
