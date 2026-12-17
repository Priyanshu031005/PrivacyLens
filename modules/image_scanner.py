
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


def extract_image_metadata(uploaded_file):
    """
    Extract metadata from an uploaded image.
    """

    metadata = {}

    try:
        image = Image.open(uploaded_file)

        # Basic image information
        metadata["Format"] = image.format
        metadata["Width"] = image.width
        metadata["Height"] = image.height
        metadata["Color Mode"] = image.mode

        # Extract EXIF information
        exif_data = image.getexif()

        for tag_id, value in exif_data.items():

            tag_name = TAGS.get(tag_id, str(tag_id))

            if tag_name == "GPSInfo":
                continue

            if isinstance(value, bytes):
                value = value.hex()

            metadata[tag_name] = str(value)

        # Extract GPS information
        gps_info = exif_data.get_ifd(0x8825)

        gps_metadata = {}

        for key, value in gps_info.items():

            tag_name = GPSTAGS.get(key, str(key))
            gps_metadata[tag_name] = str(value)

        if gps_metadata:
            metadata["GPS Information"] = gps_metadata

        return metadata

    except Exception as error:
        return {"Error": str(error)}
