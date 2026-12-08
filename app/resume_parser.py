
import pdfplumber
from docx import Document
import os


def extract_pdf_text(file_path):

    text = ""

    with pdfplumber.open(file_path) as pdf:

        for page in pdf.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    return text

def extract_docx_text(file_path):

    document = Document(file_path)

    text = ""

    # Extract paragraphs
    for paragraph in document.paragraphs:

        text += paragraph.text + "\n"

    # Extract tables
    for table in document.tables:

        for row in table.rows:

            for cell in row.cells:

                text += cell.text + " "

            text += "\n"

    return text

def extract_resume_text(file_path):

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":

        return extract_pdf_text(file_path)

    elif extension == ".docx":

        return extract_docx_text(file_path)

    else:

        raise ValueError("Unsupported file format")
