import fitz

def pdf_bytes_to_text(text:str)->str:
    try:
        text = ""
        with fitz.open(stream=str, filetype="pdf") as doc:
            for page in doc:
                text += page.get_text("text",sort=True) + " "
        return text.strip()
    except Exception as e:
        print(f"Error parsing PDF: {e}")
        return ""