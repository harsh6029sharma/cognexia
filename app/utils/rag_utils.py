import re

def clean_text(text: str) -> str:
    # 1. New lines and  tabs replacing with single lines
    text = re.sub(r'\s+', ' ', text)
    
    # 2. Non-ASCII characters removing
    text = text.encode("ascii", "ignore").decode()
    
    # 3. Headers/Footers patterns
    text = re.raw_string_re = re.sub(r'Page \d+ of \d+', '', text)

    return text.strip()