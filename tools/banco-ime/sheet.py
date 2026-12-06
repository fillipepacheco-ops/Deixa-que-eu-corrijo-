import sys,json
from PIL import Image, ImageDraw
y=sys.argv[1]; ns=[int(x) for x in sys.argv[2].split(',')]
d={q['n']:q for q in json.load(open(f'/tmp/ime/out/{y}.json'))['questions']}
parts=[]
def im(tag):
    if not tag: return Image.new('L',(200,30),200)
    p=tag.split('[[img:/banco/ime/')[1].split('|')[0]
    return Image.open('/tmp/ime/out/img/'+p)
for n in ns:
    q=d[n]; s=im(q['st']); parts.append(s)
    ops=[im(o) for o in q['op']]
    for L,o in zip('ABCDE',ops):
        row=Image.new('L',(o.width+40,o.height),255); ImageDraw.Draw(row).text((2,2),L+')',fill=0); row.paste(o,(40,0)); parts.append(row)
    parts.append(Image.new('L',(1400,4),0))
W=max(p.width for p in parts); H=sum(p.height+10 for p in parts)
c=Image.new('L',(W,H),255); yy=0
for p in parts: c.paste(p,(0,yy)); yy+=p.height+10
c.thumbnail((1400,5000)); c.save(sys.argv[3])
