import json, re, unicodedata
def fold(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if c.isalnum() or c in ".()")
    return s.encode("ascii", "ignore").decode().lower()
SUBJ = {"fisica": "Física", "portugues": "Língua Portuguesa", "ingles": "Inglês", "matematica": "Matemática", "quimica": "Química"}
def labels(P):
    out = []
    for pi, ws in enumerate(P):
        for i, w in enumerate(ws):
            f = fold(w[0])
            m = re.fullmatch(r"questao(\d{1,2})\.?", f)
            if m:
                out.append((int(m.group(1)), pi, i)); continue
            if f == "questao" and i + 1 < len(ws):
                m = re.fullmatch(r"(\d{1,2})\.?", fold(ws[i + 1][0]))
                if m: out.append((int(m.group(1)), pi, i))
    return out
