import re,collections
from load import load
from rules import NEED
Q=load()
bad=[]
for q in Q:
    for d,t,s in q["tags"]:
        r=NEED.get(s)
        if r and not re.search(r,q["_txt"]): bad.append((q["id"],s))
print(len(bad))
for b in bad: print(*b)
