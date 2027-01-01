"""Original (CC0) 16x16 things that are symmetrical on purpose: mirrored (crown, heart, bell, shield, skull, hourglass, butterfly, star, ring), the same after every quarter
turn (coin, wheel, saw blade, snowflake, donut, flower head), and symmetrical with one uneven part where that is right (clock hands, compass needle, pizza toppings, the teeth of a key).
Only half or a quarter of each is drawn and the rest is its exact copy, so outline and markings cannot be off centre. The light is added afterwards and falls from the top left.
usage: shapes.py   draws everything into data/images/synthetic7 and updates its rows in data/dataset.jsonl. Safe to re-run: other rows stay as they are."""
import zlib,numpy as np
from crafting import METALS,paint,main
from synth2 import GEMS,WOOD
# '#' rim, x body, g groove, y and s second and third material, - dark hole, '.' empty
HALF={'crown':"""
........
........
.......#
......#x
.##...#x
.#x#.#xx
.#xx#xxx
.#xxgxxx
.#xxgxxx
.#xyygxy
.#xyygxy
.#gggggg
.#xxxxxx
.#######
........
........""",
'heart':"""
........
........
...###..
..#xxx#.
.#xxxxx#
.#xxxxxx
.#xxxxxx
.#xxxxxx
..#xxxxx
...#xxxx
....#xxx
.....#xx
......#x
.......#
........
........""",
'bell':"""
........
.......#
......#x
.....##x
....#xxx
...#xxxx
...#xxxx
...#xxxx
...#xxxx
...#xxxx
..#xxxxx
.#gggggg
.#xxxxxx
.#######
......#y
.......#""",
'shield':"""
........
.#######
.#xxxxxy
.#xxxxxy
.#xxxxxy
.#xxxxxy
.#yyyyyy
.#yyyyyy
.#xxxxxy
.#xxxxxy
..#xxxxy
..#xxxxy
...#xxxy
....#xxy
.....###
........""",
'skull':"""
........
........
....####
...#xxxx
..#xxxxx
.#xxxxxx
.#xxxxxx
.#x---xx
.#x---xx
.#xx--x-
..#xxxx-
..##xxxx
...#x-xx
...#x-xx
....####
........""",
'hourglass':"""
..######
..#xxxxx
..######
...#yyyy
...#ysss
....#sss
.....#ss
......#s
......#s
.....#ys
....#yss
...#ysss
...#ssss
..######
..#xxxxx
..######""",
'butterfly':"""
........
........
.....#..
.###..#.
#xxx#.#s
#xxxx##s
#xyyxx#s
#xyyxx#s
.#xxxx#s
..#xxx#s
..#xxx#s
.#xyxx#s
.#xxx#.#
..###...
........
........""",
'star':"""
........
.......#
......#x
......#x
.....#xx
.#####xx
.#xxxxxx
..#xxxxx
...#xxxx
...#xxxx
..#xxxxx
..#xxxxx
.#xxx##x
.#x##..#
.##.....
........""",
'ring':"""
........
......##
.....#yy
.....#yy
....##yy
...#xx##
..#xx#..
..#x#...
..#x#...
..#x#...
..#xx#..
..#xxx##
...#xxxx
....####
........
........"""}
QUARTER={'snowflake':"""
.......x
.....x.x
..x...xx
...x...x
....x..x
.x...x.x
..x...xx
xxxxxxxx""",
'flower head':"""
......##
.###.#xx
.#xx##xx
.#xxx#xx
..#xxxxx
.###xyyy
#xxxxyyy
#xxxxyyy"""}
KEY="""
................
..........oooo..
.........ohhlmO.
........ohlOOlmO
........olO..OmO
........olO..OmO
........OlmOOmdO
.......ohlmmmdO.
......ohlOOOOO..
.....ohlO.......
....ohlmOO......
...ohlOmmO......
..ohlO.OO.......
.ohlmOO.........
.olOmmO.........
..O.OO.........."""
def rows(t): return np.array([list(l) for l in t.strip('\n').split('\n')])
Y,X=np.mgrid[:16,:16]-7.5; D=np.hypot(X,Y)
def turned(f):
    """draw the top left quarter of f and turn it three times, so the whole is exactly the same after every quarter turn"""
    q=f[:8,:8]; return np.block([[q,np.rot90(q,-1)],[np.rot90(q,1),np.rot90(q,2)]])
def rim(m):
    """'#' on the edge of the shape m, x inside"""
    p=np.pad(m,1); e=m&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]); return np.where(e,'#',np.where(m,'x','.'))
def disc(k,name):
    r=np.random.default_rng(zlib.crc32(name.encode()))
    if k=='saw blade':
        a=(np.arctan2(Y,X)/(2*np.pi)*8+.15)%1; t=turned(rim(turned(D<=5.2+2.6*a))); t[(D>2.9)&(D<3.9)&(t=='x')]='g'; t[D<1.8]='#'; t[D<1]='.'; return t
    t=rim(D<=(6.7 if k=='coin' else 7.2))
    if k=='coin': t[(D>4)&(D<5)&(t=='x')]='g'; t[abs(X)+abs(Y)<=2]='g'; t[D<1]='x'
    if k=='wheel':
        h=D<5.2; t[h]='.'; t[(D>=4.6)&h]='#'; t[((abs(X)<1)|(abs(Y)<1))&h]='x'; t[D<2.2]='y'; t[D<1]='-'
    if k in('clock','compass'):
        t[D<5.3]='y'; t[((abs(X)<1)|(abs(Y)<1))&(D>4)&(D<5.3)]='s'
        if k=='clock': t[4:8,7]='-'; t[7,7:11]='-'
        else: t[[9,8,7],[6,7,7]]='-'; t[[8,7,6,5],[8,8,9,10]]='s'; t[6,8]=t[5,9]='s'
    if k=='donut':
        t[D<5.9]='y'; t[D<2.9]='#'; t[D<2]='.'; ring=np.argwhere((D>3.2)&(D<5.6)); r.shuffle(ring); put=[]
        for p in ring:
            if all(abs(p-q).sum()>2 for q in put) and len(put)<8: put.append(p); t[tuple(p)]='s'
    if k=='pizza':
        t[D<5.8]='y'; put=[]; spots=np.argwhere(D<4.6); r.shuffle(spots)
        for y,x in spots:
            if all(max(abs(y-v),abs(x-u))>2 for v,u in put) and len(put)<5 and (D[y:y+2,x:x+2]<5.4).all(): put.append((y,x)); t[y:y+2,x:x+2]='s'
    return t
def lit(t):
    """plain letters -> crafting.py letters: rim o/O, body h l m d, materials A/B and C/D, each light towards the top left and dark towards the bottom right"""
    b=np.isin(t,list('#xygs-')); y,x=np.nonzero(b); k=Y+X; lo,hi=k[b].min(),k[b].max(); u=(k-lo)/(hi-lo); w=u<=.5
    o=np.where(t=='#',np.where(w,'o','O'),t); o=np.where(t=='x',np.select([u<.3,u<=.5,u<.72],['h','l','m'],'d'),o)
    return '\n'.join(map(''.join,np.where(t=='y',np.where(w,'A','B'),np.where(t=='s',np.where(w,'C','D'),np.where(t=='-','O',o)))))
def shape(k,name):
    if k=='key': return KEY
    if k in HALF: h=rows(HALF[k]); return lit(np.hstack([h,h[:,::-1]]))
    if k in QUARTER: q=rows(QUARTER[k]); assert (q==q.T).all(),k; h=np.hstack([q,q[:,::-1]]); return lit(np.vstack([h,h[::-1]]))
    return lit(disc(k,name))
RED=((226,70,62),(166,32,38)); BLUE=((96,140,232),(52,84,180)); GREEN=((92,196,104),(40,128,64)); GOLD=((250,214,96),(206,150,46)); SAND=((240,214,142),(210,172,96)); IRON=((214,214,218),(150,150,158)); CREAM=((244,238,216),(216,206,178)); DARK=((74,62,58),(46,38,38)); PINK=((244,150,186),(214,104,150)); CHOC=((122,78,54),(88,54,38)); WHITE=((246,244,240),(218,214,214)); CHEESE=((250,206,96),(232,172,66)); SKY=((128,206,236),(74,154,204))
GLASS=((226,240,244),(172,206,218)); BONE=(224,218,190); DOUGH=(214,156,92)
HELD={'brass bell','wooden shield','blue butterfly','silver coin','spruce wheel'}   # never drawn: to test names the model has not practised
def everything():
    """same rows as crafting.everything()"""
    def M(n,c,k,cat,pur,mat,part,cap=(),w=.9,y=GOLD,s=RED): return (n,paint(shape(k,n),c,dict(zip('ABCD',map(np.array,(*y,*s))))),k,cat,pur,mat,part,list(cap)+['golden'+n[4:]]*n.startswith('gold '),w)
    L=[]; add=lambda *a,**k:L.append(M(*a,**k))
    for m,g,n in(('gold',RED,'red'),('silver',BLUE,'blue'),('iron',GREEN,'green'),('copper',BLUE,'blue'),('rose gold',PINK,'pink'),('platinum',RED,'red')): add(f'{m} crown',METALS[m],'crown','wearable','worn by a king or queen',m,f'three {n} gems and even points',[f'{m} crown with {n} gems',f'royal crown made of {m}'],3. if m=='gold' else .9,y=g)
    for n,c,w in(('red heart',(214,36,48),3.),('pink heart',(236,120,164),.9),('blue heart',(64,112,220),.9),('green heart',(70,176,84),.9),('purple heart',(140,76,196),.9),('golden heart',(246,200,66),.9),('black heart',(60,54,66),.9)): add(n,c,'heart','trinket','stands for life or love',n.split()[0],'two even lobes and a point',[f'{n} symbol'],w)
    for m in('gold','iron','copper','bronze','silver'): add(f'{m} bell',METALS[m],'bell','trinket','rings when struck',m,'a wide mouth and a clapper in the middle',[f'bell made of {m}',f'hanging {m} bell'],2. if m=='gold' else .9,y=DARK)
    for n,c,y,q in(('iron shield','iron',RED,'red'),('gold shield','gold',BLUE,'blue'),('steel shield','steel',GOLD,'gold'),('copper shield','copper',CREAM,'white'),('bronze shield','bronze',GREEN,'green')): add(n,METALS[c],'shield','shield','blocks attacks',c,f'a {q} cross in the middle',[f'{c} knight shield with a {q} cross',f'heater shield made of {c}'],2. if c=='iron' else .9,y=y)
    for n,c,w in(('skull',BONE,3.),('golden skull',METALS['gold'],.9),('dark skull',(74,72,80),.9),('ice skull',(150,196,240),.9)): add(n,c,'skull','mob part','dropped by skeletons',(n.split()[0] if ' ' in n else 'bone'),'two even eye holes',[f'front view of a {n}',f'{n} with teeth'],w)
    for n,y,s,w in(('hourglass',WOOD['oak'],SAND,3.),('golden hourglass',METALS['gold'],SAND,.9),('iron hourglass',METALS['iron'],RED,.9),('magic hourglass',(96,64,140),PINK,.9)): add(n,y,'hourglass','tool','measures time with falling sand','glass','two even bulbs in a frame',[f'{n} with falling sand','sand timer in a frame'],w,y=GLASS,s=s)
    for n,c,y,w in(('orange butterfly',(232,128,40),WHITE,2.),('yellow butterfly',(240,206,70),RED,.9),('pink butterfly',(238,130,176),WHITE,.9),('green butterfly',(92,184,92),GOLD,.9),('purple butterfly',(146,88,206),SKY,.9),('white butterfly',(226,226,232),SKY,.9)): add(n,c,'butterfly','creature','a small flying insect','wings','two matching pairs of spotted wings',[f'{n} with open wings seen from above'],w,y=y,s=DARK)
    for n,c,w in(('gold star','gold',3.),('silver star','silver',.9),('copper star','copper',.9)): add(n,METALS[c],'star','trinket','an award or decoration',c,'five even points',[f'five pointed {n}'],w)
    for n,c in(('red star',(214,48,48)),('blue star',(72,120,224))): add(n,c,'star','trinket','an award or decoration',n.split()[0],'five even points',[f'five pointed {n}'])
    for m,y,g in(('gold',SKY,'diamond'),('gold',RED,'ruby'),('silver',BLUE,'sapphire'),('iron',GREEN,'emerald'),('copper',WHITE,'pearl')): add(f'{m} ring with a {g}',METALS[m],'ring','trinket','worn on a finger for an effect',m,'a gem on top of a round band',[f'{g} ring, {m} band',f'{m} ring']+['ring with a gem']*(g=='diamond'),1.5,y=y)
    for m in('gold','iron','copper','bronze','platinum','tin','brass'): add(f'{m} coin',METALS[m],'coin','coin','money for trading',m,'a raised round edge and a small ring in the middle',[f'round {m} coin',f'coin made of {m}, front view'],3. if m=='gold' else .9)
    for n,c,y,w in(('wooden wheel','oak',IRON,3.),('dark oak wheel','dark oak',IRON,.9),('birch wheel','birch',DARK,.9),('acacia wheel','acacia',IRON,.9),('crimson wheel','crimson',GOLD,.9)): add(n,WOOD[c],'wheel','machine part','rolls under a cart',c,'four even spokes and a metal hub',[f'round {n} with spokes','cart wheel'],w,y=y)
    for m in('iron','steel','gold','copper','titanium'): add(f'{m} saw blade',METALS[m],'saw blade','machine part','cuts wood when it spins',m,'slanted teeth all around and a hole in the middle',[f'round {m} saw blade with teeth']+['saw blade','circular saw blade']*(m=='iron'),3. if m=='iron' else .9)
    add('diamond saw blade',GEMS['diamond'],'saw blade','machine part','cuts stone when it spins','diamond','slanted teeth all around and a hole in the middle',['round diamond saw blade with teeth'])
    for n,c,w in(('snowflake',(206,232,248),3.),('blue snowflake',(120,178,240),.9),('purple snowflake',(178,150,236),.9),('golden snowflake',(246,206,96),.9)): add(n,c,'snowflake','crafting ingredient','a single flake of snow','ice','matching arms on every side',[f'{n} crystal with even arms'],w)
    for n,c,y,w in(('clock','gold',CREAM,3.),('silver clock','silver',SKY,.9),('copper clock','copper',CREAM,.9),('iron clock','iron',DARK,.9)): add(n,METALS[c],'clock','tool','shows the time',c,'a round face with two hands',[f'round {n} with two hands',f'{c} pocket watch face'],w,y=y,s=GOLD if y==DARK else CHOC)
    for n,c,w in(('compass','iron',3.),('golden compass','gold',.9),('copper compass','copper',.9)): add(n,METALS[c],'compass','tool','points the way',c,'a round face with one red needle',[f'round {n} with a red needle'],w,y=DARK if c=='iron' else CREAM)
    for n,y,s,w in(('donut',PINK,WHITE,3.),('chocolate donut',CHOC,PINK,.9),('blue frosted donut',SKY,WHITE,.9),('vanilla donut',CREAM,RED,.9),('green frosted donut',GREEN,GOLD,.9)): add(n,DOUGH,'donut','food','eaten to restore hunger','dough','a round hole and scattered sprinkles',[f'round {n} with sprinkles',f'{n.replace("donut","doughnut")}'],w,y=y,s=s)
    for n,y,s,w in(('pizza',CHEESE,RED,3.),('mushroom pizza',CHEESE,CREAM,.9),('olive pizza',CHEESE,DARK,.9),('tomato pizza',RED,GREEN,.9)): add(n,DOUGH,'pizza','food','eaten to restore hunger','dough','an even round crust and scattered toppings',[f'whole round {n}'],w,y=y,s=s)
    for n,c,y in(('white',(232,232,236),GOLD),('pink',(238,140,180),GOLD),('blue',(88,128,226),WHITE),('red',(206,52,50),DARK),('yellow',(244,208,70),CHOC),('purple',(150,96,210),GOLD)): add(f'{n} flower head',c,'flower head','plant','a flower without its stem','petals','eight even petals around the middle',[f'{n} blossom seen from above',f'{n} daisy head'],1.5,y=y)
    for m in('gold','iron','copper','silver','bronze','steel'): add(f'{m} key',METALS[m],'key','tool','opens a lock',m,'a round bow, and teeth on one side only',[f'key made of {m}',f'old {m} key']+['key']*(m=='iron'),12. if m in('iron','gold') else 5.)   # high, because the style check scores thin shapes low and cuts their practice to a fifth
    assert not HELD&{e[0] for e in L}; return L
if __name__=='__main__': main(everything,'synthetic7','shapes.py')
