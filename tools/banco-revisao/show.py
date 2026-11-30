import sys,re
from load import load
Q={q["id"]:q for q in load()}
for i in sys.argv[1:]:
    q=Q[i]; print(f"== {i} {[s for d,t,s in q['tags']]}")
    print("  ", re.sub(r"\s+"," ",q["_own"])[:int(__import__('os').environ.get('L','420'))])
