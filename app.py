
import streamlit as st
import io
from datetime import datetime
from xml.sax.saxutils import escape

from modules.sanitizer import sanitize_image, sanitize_pdf
from modules.image_scanner import extract_image_metadata
from modules.pdf_scanner import extract_pdf_metadata
from modules.risk_analyzer import analyze_privacy_risk

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER


# --------------------------------------------------
# 1. APPLICATION CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="PrivacyLens",
    page_icon="🔐",
    layout="wide"
)


# --------------------------------------------------
# 2. CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0B1120;
    color: #E5E7EB;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

h1, h2, h3 {
    color: #F1F5F9 !important;
}

p, label {
    color: #CBD5E1;
}

[data-testid="stMetric"] {
    background: #172338;
    border: 1px solid #263B52;
    padding: 20px;
    border-radius: 12px;
}

[data-testid="stMetricValue"] {
    color: #5EEAD4;
}

.stButton > button,
.stDownloadButton > button {
    background-color: #0F766E;
    color: white;
    border: 1px solid #14B8A6;
    border-radius: 9px;
    padding: 10px 20px;
    font-weight: 600;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background-color: #115E59;
    color: white;
}

[data-testid="stFileUploader"] {
    background: #172338;
    border: 1px dashed #2DD4BF;
    border-radius: 12px;
    padding: 15px;
}

[data-testid="stSidebar"] {
    background-color: #111C2E;
}

.stProgress > div > div > div {
    background-color: #2DD4BF;
}

hr {
    border-color: #263B52 !important;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 3. SESSION STATE INITIALIZATION
# --------------------------------------------------

defaults = {
    "file_bytes": None,
    "file_name": None,
    "file_type": None,
    "file_size": None,
    "metadata": None,
    "risk_result": None,
    "clean_data": None,
    "clean_filename": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# 4. SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("🔐 PrivacyLens")
st.sidebar.caption("Digital Privacy Protection")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home",
        "🔍 Metadata Scanner",
        "🛡️ Risk Analysis",
        "🧹 Metadata Sanitizer",
        "📄 Privacy Reports",
        "ℹ️ About"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Your Privacy. Your Control.")


# --------------------------------------------------
# 5. HELPER FUNCTION - PDF REPORT
# --------------------------------------------------

def generate_pdf_report(
    file_name,
    file_type,
    file_size,
    metadata,
    risk_result,
    is_sanitized
):

    pdf_buffer = io.BytesIO()

    pdf = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()
    story = []

    navy = colors.HexColor("#142B45")
    teal = colors.HexColor("#16A085")
    light_blue = colors.HexColor("#EAF2F8")
    light_gray = colors.HexColor("#F4F6F7")

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=navy,
        fontSize=23,
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        textColor=teal,
        fontSize=10,
        alignment=TA_CENTER,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=navy,
        fontSize=14,
        spaceBefore=15,
        spaceAfter=10
    )

    cell_style = ParagraphStyle(
        "CellStyle",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        wordWrap="CJK"
    )

    # Report heading
    story.append(
        Paragraph("PRIVACYLENS", title_style)
    )

    story.append(
        Paragraph(
            "DIGITAL PRIVACY ASSESSMENT REPORT",
            subtitle_style
        )
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=2,
            color=teal
        )
    )

    story.append(Spacer(1, 15))

    # File information
    story.append(
        Paragraph("1. FILE INFORMATION", heading_style)
    )

    file_data = [
        ["File Name", file_name],
        ["File Format", file_type],
        ["File Size", f"{file_size / 1024:.2f} KB"],
        ["Report Date", datetime.now().strftime("%d-%m-%Y %H:%M")]
    ]

    file_table_data = [
        [
            Paragraph(f"<b>{escape(str(row[0]))}</b>", cell_style),
            Paragraph(escape(str(row[1])), cell_style)
        ]
        for row in file_data
    ]

    file_table = Table(
        file_table_data,
        colWidths=[1.7 * inch, 5.1 * inch]
    )

    file_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), light_blue),
        ("BACKGROUND", (1, 0), (1, -1), light_gray),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.white),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(file_table)

    # Risk analysis
    story.append(
        Paragraph("2. PRIVACY RISK ANALYSIS", heading_style)
    )

    risk_data = [
        [
            Paragraph("<b>Risk Score</b>", cell_style),
            Paragraph("<b>Risk Level</b>", cell_style)
        ],
        [
            Paragraph(
                f"<b>{risk_result['score']}/100</b>",
                cell_style
            ),
            Paragraph(
                f"<b>{escape(str(risk_result['risk_level']))}</b>",
                cell_style
            )
        ]
    ]

    risk_table = Table(
        risk_data,
        colWidths=[3.4 * inch, 3.4 * inch]
    )

    risk_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1), light_blue),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.white),
        ("PADDING", (0, 0), (-1, -1), 12),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    story.append(risk_table)

    # Metadata
    story.append(
        Paragraph("3. EXTRACTED METADATA", heading_style)
    )

    metadata_data = [
        [
            Paragraph("<b>Metadata Field</b>", cell_style),
            Paragraph("<b>Extracted Value</b>", cell_style)
        ]
    ]

    for key, value in metadata.items():
        metadata_data.append([
            Paragraph(escape(str(key)), cell_style),
            Paragraph(escape(str(value)), cell_style)
        ])

    metadata_table = Table(
        metadata_data,
        colWidths=[2.2 * inch, 4.6 * inch],
        repeatRows=1
    )

    metadata_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, light_gray]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(metadata_table)

    # Privacy issues
    story.append(
        Paragraph("4. DETECTED PRIVACY ISSUES", heading_style)
    )

    if risk_result["findings"]:

        for finding in risk_result["findings"]:

            issue_text = (
                f"<b>Issue:</b> {escape(str(finding['issue']))}<br/>"
                f"<b>Risk:</b> {escape(str(finding['risk']))}<br/>"
                f"<b>Recommendation:</b> "
                f"{escape(str(finding['recommendation']))}"
            )

            story.append(
                Paragraph(issue_text, cell_style)
            )

            story.append(Spacer(1, 10))

    else:

        story.append(
            Paragraph(
                "No privacy risks detected by the current rules.",
                cell_style
            )
        )

    # Sanitization status
    story.append(
        Paragraph("5. SANITIZATION STATUS", heading_style)
    )

    status = "Completed" if is_sanitized else "Not performed"

    story.append(
        Paragraph(
            f"<b>File Sanitization:</b> {status}",
            cell_style
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=teal
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            "Generated by PrivacyLens | Digital Privacy Protection System",
            subtitle_style
        )
    )

    # Page number
    def add_page_number(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(navy)
        canvas.drawRightString(
            A4[0] - 45,
            25,
            f"Page {document.page}"
        )
        canvas.restoreState()

    pdf.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    return pdf_buffer.getvalue()


# --------------------------------------------------
# 6. HOME PAGE
# --------------------------------------------------

if page == "🏠 Home":

    with st.container(border=True):

        st.caption("🔐 DIGITAL PRIVACY PROTECTION")

        st.title("PrivacyLens")

        st.subheader("Your Privacy. Your Control.")

        st.write(
            "Analyze hidden metadata, identify privacy risks, "
            "and sanitize your images and PDF documents "
            "before sharing them online."
        )

        st.caption(
            "IMAGE SCANNING  •  PDF ANALYSIS  •  METADATA PROTECTION"
        )

    st.divider()

    st.subheader("What can PrivacyLens do?")

    col1, col2 = st.columns(2)

    with col1:
        st.info(
            "🔍 **Metadata Scanner**\n\n"
            "Discover hidden information in images and PDFs."
        )

        st.info(
            "🛡️ **Risk Analysis**\n\n"
            "Identify potential privacy risks."
        )

    with col2:
        st.info(
            "🧹 **Metadata Sanitizer**\n\n"
            "Remove standard hidden metadata."
        )

        st.info(
            "📄 **Privacy Reports**\n\n"
            "Generate downloadable privacy reports."
        )

    st.divider()

    if st.session_state["file_name"]:
        st.success(
            f"Last analyzed document: {st.session_state['file_name']}"
        )
    else:
        st.info("Start by opening Metadata Scanner from the sidebar.")


# --------------------------------------------------
# 7. METADATA SCANNER PAGE
# --------------------------------------------------

elif page == "🔍 Metadata Scanner":

    st.title("🔍 Metadata Scanner")

    st.write(
        "Upload an image or PDF to discover its hidden metadata."
    )

    uploaded_file = st.file_uploader(
        "Choose an image or PDF",
        type=["jpg", "jpeg", "png", "pdf"],
        key="privacy_upload"
    )

    if uploaded_file is not None:

        st.success("File uploaded successfully!")

        file_bytes = uploaded_file.getvalue()

        st.write("**File Name:**", uploaded_file.name)

        st.write(
            "**File Size:**",
            f"{uploaded_file.size / 1024:.2f} KB"
        )

        # Clear old results if a different file is uploaded
        if (
            st.session_state["file_name"] != uploaded_file.name
            or st.session_state["file_bytes"] != file_bytes
        ):

            st.session_state["file_bytes"] = file_bytes
            st.session_state["file_name"] = uploaded_file.name
            st.session_state["file_type"] = uploaded_file.type
            st.session_state["file_size"] = uploaded_file.size
            st.session_state["metadata"] = None
            st.session_state["risk_result"] = None
            st.session_state["clean_data"] = None
            st.session_state["clean_filename"] = None

        st.divider()

        if st.button("🔍 Analyze Document"):

            try:

                file_stream = io.BytesIO(file_bytes)

                if uploaded_file.type.startswith("image/"):

                    metadata = extract_image_metadata(file_stream)

                elif uploaded_file.type == "application/pdf":

                    metadata = extract_pdf_metadata(file_stream)

                else:

                    metadata = {"Error": "Unsupported file type"}

                if "Error" in metadata:

                    st.error(metadata["Error"])

                    st.session_state["metadata"] = None
                    st.session_state["risk_result"] = None

                else:

                    risk_result = analyze_privacy_risk(metadata)

                    st.session_state["metadata"] = metadata
                    st.session_state["risk_result"] = risk_result

                    st.success("Document analysis completed!")

            except Exception as error:

                st.error(f"Analysis failed: {error}")

        if st.session_state["metadata"] is not None:

            st.divider()

            st.subheader("📋 Extracted Metadata")

            for key, value in st.session_state["metadata"].items():
                st.write(f"**{key}:** {value}")

            st.success(
                "Analysis results are saved. "
                "You can view Risk Analysis from the sidebar."
            )

    else:

        st.info("Upload an image or PDF to begin analysis.")


# --------------------------------------------------
# 8. RISK ANALYSIS PAGE
# --------------------------------------------------

elif page == "🛡️ Risk Analysis":

    st.title("🛡️ Privacy Risk Analysis")

    risk_result = st.session_state["risk_result"]

    if risk_result is None:

        st.info(
            "Please upload and analyze a document "
            "in Metadata Scanner first."
        )

    else:

        st.write(
            f"**Analyzed File:** {st.session_state['file_name']}"
        )

        score = risk_result["score"]
        risk_level = risk_result["risk_level"]

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Privacy Risk Score", f"{score}/100")

        with col2:
            st.metric("Risk Level", risk_level)

        st.progress(max(0, min(score, 100)) / 100)

        st.subheader("⚠️ Detected Privacy Issues")

        if risk_result["findings"]:

            for finding in risk_result["findings"]:

                st.warning(
                    f"**{finding['issue']}**\n\n"
                    f"Risk: {finding['risk']}\n\n"
                    f"Recommendation: {finding['recommendation']}"
                )

        else:

            st.success(
                "No privacy risks detected by the current rules."
            )


# --------------------------------------------------
# 9. METADATA SANITIZER PAGE
# --------------------------------------------------

elif page == "🧹 Metadata Sanitizer":

    st.title("🧹 Metadata Sanitizer")

    st.write(
        "Remove standard hidden metadata from your uploaded document."
    )

    if st.session_state["file_bytes"] is None:

        st.info(
            "Please upload a document in Metadata Scanner first."
        )

    else:

        st.write(
            f"**Selected File:** {st.session_state['file_name']}"
        )

        if st.button("🧹 Clean My File"):

            try:

                file_stream = io.BytesIO(
                    st.session_state["file_bytes"]
                )

                if st.session_state["file_type"].startswith("image/"):

                    clean_data = sanitize_image(file_stream)

                elif st.session_state["file_type"] == "application/pdf":

                    clean_data = sanitize_pdf(file_stream)

                else:

                    raise ValueError("Unsupported file type")

                if hasattr(clean_data, "getvalue"):
                    clean_data = clean_data.getvalue()
                elif hasattr(clean_data, "read"):
                    clean_data = clean_data.read()

                st.session_state["clean_data"] = clean_data

                st.session_state["clean_filename"] = (
                    "cleaned_" + st.session_state["file_name"]
                )

                st.success("Metadata sanitization completed!")

            except Exception as error:

                st.error(f"Sanitization failed: {error}")

        if st.session_state["clean_data"] is not None:

            st.download_button(
                label="⬇️ Download Cleaned File",
                data=st.session_state["clean_data"],
                file_name=st.session_state["clean_filename"],
                mime=st.session_state["file_type"],
                key="clean_download"
            )


# --------------------------------------------------
# 10. PRIVACY REPORTS PAGE
# --------------------------------------------------

elif page == "📄 Privacy Reports":

    st.title("📄 Privacy Reports")

    st.write(
        "Generate and download a detailed report of your "
        "document's privacy analysis."
    )

    metadata = st.session_state["metadata"]
    risk_result = st.session_state["risk_result"]

    if metadata is None or risk_result is None:

        st.info(
            "Please upload and analyze a document "
            "in Metadata Scanner first."
        )

    else:

        file_name = st.session_state["file_name"]
        file_type = st.session_state["file_type"]
        file_size = st.session_state["file_size"]

        is_sanitized = st.session_state["clean_data"] is not None

        st.success("Your privacy report is ready.")

        # TXT REPORT
        report_lines = [
            "PRIVACYLENS - PRIVACY RISK REPORT",
            "=" * 45,
            "",
            f"File Name: {file_name}",
            f"File Format: {file_type}",
            f"File Size: {file_size / 1024:.2f} KB",
            f"Report Date: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            "",
            "EXTRACTED METADATA",
            "-" * 30
        ]

        for key, value in metadata.items():
            report_lines.append(f"{key}: {value}")

        report_lines.extend([
            "",
            "PRIVACY RISK ANALYSIS",
            "-" * 30,
            f"Privacy Risk Score: {risk_result['score']}/100",
            f"Risk Level: {risk_result['risk_level']}",
            "",
            "DETECTED PRIVACY ISSUES",
            "-" * 30
        ])

        if risk_result["findings"]:

            for finding in risk_result["findings"]:

                report_lines.extend([
                    f"Issue: {finding['issue']}",
                    f"Risk: {finding['risk']}",
                    f"Recommendation: {finding['recommendation']}",
                    ""
                ])

        else:

            report_lines.append("No privacy risks detected.")

        report_lines.extend([
            "",
            "SANITIZATION STATUS",
            "-" * 30,
            "Sanitized: " + ("Yes" if is_sanitized else "No"),
            "",
            "=" * 45,
            "Generated by PrivacyLens"
        ])

        privacy_report = "\n".join(report_lines)

        st.download_button(
            label="⬇️ Download TXT Report",
            data=privacy_report,
            file_name="PrivacyLens_Report.txt",
            mime="text/plain",
            key="txt_report"
        )

        # PDF REPORT
        try:

            pdf_data = generate_pdf_report(
                file_name,
                file_type,
                file_size,
                metadata,
                risk_result,
                is_sanitized
            )

            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_data,
                file_name="PrivacyLens_Report.pdf",
                mime="application/pdf",
                key="pdf_report"
            )

        except Exception as error:

            st.error(f"PDF report generation failed: {error}")


# --------------------------------------------------
# 11. ABOUT PAGE
# --------------------------------------------------

elif page == "ℹ️ About":

    st.title("ℹ️ About PrivacyLens")

    st.subheader("Digital Document Metadata Analysis and Privacy Protection System")

    st.write(
        "PrivacyLens is a cybersecurity-focused project designed "
        "to help users understand the hidden information stored "
        "inside digital images and PDF documents."
    )

    st.divider()

    st.subheader("Core Features")

    st.markdown("""
    - **Metadata Extraction:** Reads available metadata from images and PDFs.
    - **Privacy Risk Analysis:** Identifies potentially sensitive metadata.
    - **Metadata Sanitization:** Removes supported metadata before sharing.
    - **Privacy Reports:** Generates downloadable TXT and PDF reports.
    """)

    st.divider()

    st.subheader("Technologies Used")

    st.markdown("""
    - Python
    - Streamlit
    - Pillow
    - PDF processing libraries
    - ReportLab
    """)

    st.divider()

    st.caption(
        "PrivacyLens | Digital Privacy Protection System"
    )


# --------------------------------------------------
# 12. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "🔐 PrivacyLens | Your Privacy. Your Control."
)
