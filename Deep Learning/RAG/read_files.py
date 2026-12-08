from pypdf import PdfReader
def read_file(file):
    text = ""
    try:
        reader = PdfReader(file)
        for page in reader.pages:
            text += f"{page.extract_text() or ''}\n"
    except Exception as e:
        print(f"Error: {e}")

    return text