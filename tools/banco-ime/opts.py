import sys,json
from PIL import Image, ImageDraw
y=sys.argv[1]; rng=sys.argv[2].split('-'); a,b=int(rng[0]),int(rng[1])
d={q['n']:q for q in json.load(open(f'/tmp/ime/out/{y}.json'))['questions']}
def im(tag):
    if not tag: return Image.new('L',(80,30),120)
    p=tag.split('[[img:/banco/ime/')[1].split('|')[0]
    return Image.open('/tmp/ime/out/img/'+p)
rows=[]
for n in range(a,b+1):
    ops=[im(o) for o in d[n]['op']]
    ops=[o.resize((max(1,int(o.width*min(1,70/o.height,560/o.width))),max(1,int(o.height*min(1,70/o.height,560/o.width))))) for o in ops]
    W=40+sum(o.width+25 for o in ops); H=max(o.height for o in ops)+6
    r=Image.new('L',(W,H),255); dr=ImageDraw.Draw(r); dr.text((2,2),str(n),fill=0); x=40
    for L,o in zip('ABCDE',ops):
        dr.text((x,0),L,fill=0); r.paste(o,(x+10,3)); dr.line((x+o.width+18,0,x+o.width+18,H),fill=160); x+=o.width+25
    rows.append(r)
W=max(r.width for r in rows); H=sum(r.height+4 for r in rows)
c=Image.new('L',(W,H),255); yy=0
for r in rows: c.paste(r,(0,yy)); yy+=r.height+4
c.save(sys.argv[3])
