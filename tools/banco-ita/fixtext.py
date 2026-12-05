import re
def fix(t):
    """texto só para busca/classificação: tira acentos soltos (a busca já ignora acentos)."""
    t = re.sub(r"[´`˜ˆ¨¸]", "", t).replace("ı", "i")
    t = re.sub(r"\(cid:\d+\)", " ", t)
    t = re.sub(r"(\w)- (\w)", r"\1\2", t)
    return re.sub(r"\s+", " ", t).strip()
