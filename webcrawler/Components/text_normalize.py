import re

def change_space_text(text):
    text= re.sub(r'[^\S\n]+', ' ', text).strip()
    # 「改行＋スペース」などを「改行1つ」にまとめる
    text = re.sub(r' *\n+ *', '\n', text) 
    text = re.sub(r'\n+', '\n', text) 
    return text