"""Original (CC0) 16x16 item icons, hand placed: paper and magic, containers, natural things, food. Drawn in Minecraft's item manner: clear silhouette, a dark rim in the
item's own colour, light from the upper left, about ten colours, no half-transparent pixels.
Each picture is a text template, one character per pixel: '.' empty, 0-6 first material (0 dark rim ... 6 glint), a-f second, A-F third, u-z fourth material (dark to light).
Rows may be shorter than 16; load() centres the drawing on the canvas. The colour names in each variant point into RAMP (dark, middle, light).
usage: items_misc.py OUTDIR   saves every icon as a PNG.   textures() yields them."""
import collections,pathlib,sys
import numpy as np
from PIL import Image
from blocks_modded import METAL,GEM,ramp
N=16
RAMP={**METAL,**GEM,
 # cloth, leather, book covers: the dark end leans cool, the light end warm
 'red':'4E0F20 B42C2E F08E6C','blue':'1A2256 3560BC 94C0EE','green':'14382A 32843E A2D272','purple':'2A1450 7A3EB2 D0A2EE','brown':'331A12 80502C C89662','black':'15131F 37343F 7E7A84','white':'70748C D2D6DC FFFFFC',
 'teal':'0E3A42 23888A 8EDCC4','orange':'6A2410 DC7424 FFC870','pink':'6E2448 DE7A9C FFD0CC','yellow':'74480E E4B030 FFF09A','gray':'33343E 7C7C82 BEBCB6','tan':'5A3A22 B88A54 E8C890','cream':'7A5C3C E0CCA0 FFF8DC',
 'glass':'48688C 9CC4E0 F6FFFF','cork':'4A2A18 A8743E DCB078','clay':'5A2A1E B4643C E8A672','flame':'C84A14 FFB52E FFF8B8','wax':'8A7452 E8DAB6 FFFDF0','leaf':'153A1E 3C8A34 9ED25C','stem':'1E4420 4C9038 A4D468','bone':'7C7058 DDD4B4 FFFDEC',
 'applered':'5A0F1C C8262A FF8A5E','applegreen':'35601A 86B830 DCEE88','peach':'8A3A2E EE9468 FFDCA8','plum':'22143E 5E3A7E A884C0','berry':'541036 B4285E F08CA4','amber':'6A3A16 C8863A F2C880','pinkw':'8E4A7A E0B4D0 FFF2F8',
 'crust':'5E3214 C4803A F0C27C','toast':'7A4E24 DEB06A FAE2AC','cheese':'9A5A12 F0BC3C FFF0A0','sponge':'8A5A2A E4B870 FCE6B0','choco':'22120E 54301F 8C5C3C','cookie':'6A3C18 C68A4A ECC488','coral':'7E2E22 E47A54 FFC8A0','roast':'4E2012 A8582A E4A060',
 'beef':'5E1020 C23A40 F28C80','pinkmeat':'8A3A4A E88E94 FFD2CA','carrotc':'7A3210 E88428 FFC878','shrimpgray':'4E5868 9AA8B0 DCE4E0',
 'paper':'7E6A4A E4D8B4 FFFDEE','parchment':'6A4824 CCA468 F2DCA2','wood':'33200F 7A5630 B88E54','darkwood':'20130E 4E3424 86603E','palewood':'5C4630 B89C70 E8D6A8',
}
ITEMS=[]
def add(cat,pur,mat,why,*shapes):
    """one plain type. each shape: (visible part, template, [(name, colour, 'ramps for 0-6, a-f, A-F, u-z'[, material])])"""
    for part,rows,V in shapes:
        for v in V: ITEMS.append((cat,pur,v[3] if len(v)>3 else mat,why,part,rows,v[0],v[1],v[2]))
def load(rows):
    """text -> 16x16 characters, centred"""
    R=[r.rstrip().replace('.',' ') for r in rows.strip('\n').split('\n')]; w=max(map(len,R)); g=np.array([list(r.ljust(w)) for r in R]); ys,xs=np.where(g!=' '); g=g[ys.min():ys.max()+1,xs.min():xs.max()+1]
    assert max(g.shape)<=N,(g.shape,rows); o=np.full((N,N),' '); y,x=(N-g.shape[0]+1)//2,(N-g.shape[1])//2; o[y:y+g.shape[0],x:x+g.shape[1]]=g; return o
SETS=('0123456','abcdef','ABCDEF','uvwxyz')
def paint(rows,ramps):
    g=load(rows); px=np.zeros((N,N,4),np.uint8); D={}
    for S,m in zip(SETS,ramps.split()): D.update(zip(S,ramp(RAMP[m],len(S))))
    for y,x in np.argwhere(g!=' '): px[y,x]=(*np.round(D[g[y,x]]).astype(int),255)
    return px
def textures():
    for cat,pur,mat,why,part,rows,name,colour,ramps in ITEMS: yield dict(kind='item',name=name,px=paint(rows,ramps),material=mat,colour=colour,cat=cat,pur=pur,part=part,why=why)

# ---------------------------------------------------------------- paper and magic
add('book','reading and learning','leather','a stiff cover protects the pages inside',
('closed cover lying flat, with white page edges on one side','''
......2222
....22555522
..225554444422
2255444444444432
3344444444444432
.f33444444443321
.dff334444332121
.eddff3333122121
11eeddff22122100
..11eedd221200
....11ee2200
......1100
''',[('red book','red','red white'),('green book','green','green white'),('blue book','blue','blue white'),('black book','black','black paper'),('leather-bound book','brown','brown paper')]),
('closed cover held shut by a metal clasp over the pages','''
......2222
....22555522
..2255544444DD
2255444444EE4432
33444444EE444431
.f3344EE4444433d
.dffEF444433ddb
.eddED3333ddbbc
11eDFFEfddbbcc10
..1CEDDdbbcc10
....CBeecc10
......1100
''',[('blue book with a gold clasp','blue','blue white gold'),('red book with a silver clasp','red','red paper silver'),('leather book with a brass clasp','brown','brown paper brass')]),
('upright cover with metal corners and a gem in the middle','''
....2222222FD
...231544443EC
...2315444443e0
...2314444443e0
...231444x443e0
..231444yyw43e0
..23144yzxwv3e0
..231444xwv43e0
..2314444v443e0
..2314444443e0
.2314444443e0
.231D444443e0
.22ED333332e0
.1CEDeeeeeed0
..00000000000
''',[('purple spell book with a green gem','purple','purple paper gold emerald'),('blue spell book with a red gem','blue','blue paper gold ruby'),('black spell book with a purple gem','black','black paper silver purple'),('green spell book with a yellow gem','green','green paper gold topaz')]),
('upright cover with a bright moon and stars on the front','''
....222222221
...23154444431
...2314EE4443e0
...231EE444E3e0
...23EE444443e0
..231EE444443e0
..231EEE44E43e0
..2314EEEEE43e0
..231444EE443e0
..231E444443e0
.231444E443e0
.2314444443e0
.2213333332e0
.1deeeeeeeed0
..00000000000
''',[('blue spell book with a gold moon','blue','blue paper gold'),('black spell book with a silver moon','black','black paper silver'),('red spell book with a gold moon','red','red paper gold')]),
('book standing up, seen from the spine, with metal bands across it','''
.........22
.......22ff22
.....22ffeee52
...22ffeee5544
.22ffeee554443
.352ee55444443
.3435544444443
.CEDB444444433
.34315444444433
.34315444444432
.34315444444331
.CEDB4444433310
.243144433310
..2314331110
...2131100
....100
''',[('old brown book','brown','brown paper brass'),('thick red book','red','red paper gold'),('thick green book','green','green paper gold')]))
add('open book','reading and learning','paper','it lies open so both pages can be read',
('two white pages with lines of writing, side by side','''
.2ffff...ffff2
2fffffe.dffffe2
2fbbbfedffbbbe2
2fffffedfffffe2
2fbbbfedffbbbe2
2ffffeedffffee2
2fbbbfedffbbbe2
2fffffedfffffe2
2eeeffedffeeed1
13334eedee43331
.0000111110000
''',[('open book','brown','brown paper'),('open red book','red','red white'),('open blue book','blue','blue paper')]),
('open pages seen at an angle, with a ribbon bookmark','''
...........ff
.......fffffff2
..fff.ffffffbe2
.ffffefffbbbfe2
2fffbedfbfffbe2
2fbbfedfffbbbe2
2fffbedfbbbffe2
2fbbfedfbfffbe2
2fffbedfffbbbe1
2fbbfedfbbbfee1
2fffbedfbfeed30
2feeeeCeed33300
.23333C4330000
..000BC000
.....B
''',[('open spell book with a red bookmark','purple','purple paper red'),('open old book with a green bookmark','brown','brown parchment green'),('open notebook with a blue bookmark','black','black white blue')]))
add('map','finding the way','paper','folded flat paper with places drawn on it',
('paper folded in three with a river, green land and a red cross','''
22......112
2522..1133522
255521333355521
2555513333bbb51
2CCC51333b3bb51
25CC5133bb55551
25CCC13b3355551
2555C13b3555551
2b5551bb3355551
2bbbb133C35x5x1
2555b13CCC55x51
255551CCC35x5x1
1155513C0055551
..115100...1151
....10.......11
''',[('folded map','tan','parchment blue green red'),('treasure map','tan','cream blue green red')]),
('tilted old sheet with an island, a dotted path and a red cross','''
............2
........222241
....22225D5441
.22255555DDD41
255555555DD541
25DDD55555D441
2DDDDb55555441
2DDDD5b5b55541
25DD555b5b4441
255D55555x4x41
2555555555x441
25D555555x4x31
255555D544441
255544441111
.5441111
..11
''',[('old map','tan','parchment brown green red'),('island map','tan','cream black green red')]))
add('scroll','writing and spells','paper','paper rolled up so it is easy to carry',
('tight roll of paper lying at an angle, tied with a ribbon','''
...........22
..........2543
.........254431
........2544321
.......2544321
......zy44321
.....2xzy321
....255xxw1
...2544wvv
..25444320
.23144320
.3141430
.2413420
..12320
...110
''',[('rolled scroll with a red ribbon','red','cream paper gold red'),('rolled scroll with a blue ribbon','blue','cream paper gold blue'),('old scroll with a green ribbon','green','parchment paper gold green')]),
('sheet of writing hanging between two wooden rods','''
.bd.........bd
bdeeeeeeeeeeedc
accccccccccccba
.a24555555543a
..24b44b44b431
..255555555442
..24bb4b4bb431
..255555555442
..24b4bb4b4431
..255555555442
..24b44bb44431
.b244444444432b
bdeeeeeeeeeeedc
accccccccccccba
.a...........a
''',[('open scroll','tan','paper wood'),('spell scroll','tan','parchment purple'),('royal scroll with red rods','red','paper red')]))
add('letter','sending a message','paper','a folded envelope keeps the message private',
('sealed envelope lying at an angle, with a round wax seal','''
.............21
..........22231
.......22255541
....22255555341
.22255555533441
.23555555544441
.253335zy344441
.255553yxw43441
.255542yxv43341
.25534xwv443411
.253444444111
.22444111
.1111
''',[('letter with a red wax seal','white','paper paper gold red'),('letter with a green wax seal','white','cream paper gold green'),('letter with a blue wax seal','white','white paper gold blue')]),
('open envelope with a sheet of writing sticking out','''
...ffffffffd
...fffffffee
...fbbbbbbfe
...fffffffee
.2.fbbbbfffe.2
254fffffffee452
2354fbbbbfe4531
25354fffee45341
255354eee453441
255535444534441
255553554344441
255534444443441
255344444444341
223333333333321
.1111111111111
''',[('open letter','white','cream white'),('letter in a blue envelope','blue','blue white'),('letter in a pink envelope','pink','pink white')]))
add('staff','casting magic','wood','the long shaft holds the magic stone away from the hand',
('long wooden shaft with a round orb held by claws at the top','''
..........aaa
........3aeedb
.......3aeffdca
......34aefeddba
......44aeeddcba
......443bdccba4
.......443abba42
.......24433344
......254222221
.....2541
....2541
...2541
..2541
.2541
.241
.11
''',[('wooden staff with a blue orb','blue','wood sapphire'),('wooden staff with a red orb','red','darkwood ruby'),('wooden staff with a green orb','green','palewood emerald')]),
('long shaft curled at the top around a floating gem','''
.........2222
.......22554431
......2541114431
......241.f..241
......21.fed.241
.........fdc.241
..........b.2441
.......22225441
......25544441
.....2544111
....2541
...2541
..2541
.2541
.241
.11
''',[('wooden staff with a purple gem','purple','wood purple'),('curled staff with a yellow gem','yellow','darkwood topaz'),('white staff with a red gem','red','white ruby')]),
('straight shaft with a pointed crystal set in a metal collar','''
...........bbbb
..........befeca
.........beffdca
.......D.befedca
.......EDbeddca
.......BEEbcca
........CEDaaD
.......2BCEEDC
......2541BBB
.....2541
....2541
...CED
..2541
.2541
.241
.11
''',[('staff with a purple crystal','purple','darkwood purple gold'),('staff with a green crystal','green','wood emerald silver'),('iron staff with a blue crystal','blue','steel sapphire gold')]))
add('wand','casting magic','wood','a short thin stick is easy to point',
('short thin stick with a bright star at the tip','''
...........e
...........f
..........dfd
........effffee
..........dfd
.........41f
........541e
.......541
......541
.....541
....CEB
...2541
..25431
..2431
...11
''',[('magic wand with a yellow star','yellow','darkwood yellow silver'),('magic wand with a blue star','blue','white diamond gold'),('magic wand with a pink star','pink','purple pink gold')]),
('short tapered stick with a small crystal tip and a wrapped grip','''
.............ff
............fedc
..........CCedcb
..........CECcb
.........2541C
........2541
.......2541
......2541
.....2541
...BD541
..BEDC1
..CBEDB
.2DCBB
.241B
..11
''',[('wooden wand with a green crystal tip','green','wood emerald brown'),('dark wand with a red crystal tip','red','black ruby gold'),('pale wand with a purple crystal tip','purple','palewood purple silver')]))
add('crystal ball','seeing the future','glass','smooth glass shows the light inside it',
('clear round ball resting on a metal stand','''
.....22222
....2555442
...256655442
..25666554432
..25665544331
..255dd444321
..254ddcc4321
..14444dc3321
...144333321
...B1222221B
...CD11111DC
....BCEEDCB
.....BDDCB
...BCEEDDCCB
...AAAAAAAAA
''',[('purple crystal ball','purple','purple white gold'),('blue crystal ball','blue','sapphire white silver'),('green crystal ball','green','jade white bronze')]),
('round glowing ball with a bright star inside','''
....22222
..225554442
.22566444432
.256444f4432
2554444f44331
254444efe3321
244fffffff321
244433efe3321
2443333f33221
.14333f33221
.13333332211
..113332211
....11111
''',[('blue magic orb with a star inside','blue','sapphire white'),('red magic orb with a star inside','red','garnet yellow'),('purple magic orb with a star inside','purple','purple yellow')]),
('round ball with a slanted metal ring around it','''
............DEED
.....22222.E...D
....2554442....D
...255644432..CE
...256444433..EC
..D244443332.EC
.E.244433332FD
E..24433332FE
D...2333FFEC
C..DFFEEC1
.CEEEDC
''',[('green magic orb with a gold ring','green','emerald brown gold'),('blue magic orb with a silver ring','blue','sapphire brown silver'),('orange magic orb with a dark ring','orange','orange brown black')]))
add('rune stone','storing magic','stone','a magic sign is cut into the rock and glows',
('chipped lump of stone with a glowing sign carved into it','''
.......22222
...2222554431
..2555544443321
.255544e44444321
.255e44e44e44321
25544e4e4e443321
254444eee4443321
2444444e4444321
2344444e4444321
.234444e4443321
.223444e4433211
..1333333332211
...11222322111
.....111111
''',[('gray rune stone with a blue rune','blue','gray diamond'),('dark rune stone with a red rune','red','onyx ruby'),('sand rune stone with a green rune','green','tan emerald')]),
('tall upright slab with a glowing sign carved into it','''
.....2222
...225554321
..2554444331
..2544e44321
..254e4e4321
..25e444e321
..254e4e4321
..2444e44321
..244e4e4321
..24e444e321
..2344444321
..2344444322
.23444443321
.13333332211
..111111111
''',[('tall rune stone with a purple rune','purple','gray purple'),('tall rune stone with a yellow rune','yellow','lead yellow'),('tall green rune stone with a white rune','white','jade white')]))

# ---------------------------------------------------------------- containers
add('potion bottle','holding a drink','glass','clear glass shows how much liquid is left',
('round flask with a cork and liquid in the lower half','''
......BDB
......CEC
.....35543
......4.3
......4.3
.....44.33
...344...332
..34.......32
.3.5........2
.3dfffffeeeed2
.3cefeedddddc2
.3cdeeddddccb2
..2cddddcccb1
...2cbbbbbb1
.....11111
''',[('potion bottle filled with green liquid','green','glass emerald cork'),('potion bottle filled with red liquid','red','glass ruby cork'),('potion bottle filled with blue liquid','blue','glass sapphire cork'),('potion bottle filled with purple liquid','purple','glass purple cork')]),
('round flask leaning to one side, liquid lying level inside','''
.............CB
............DDCB
..........34.DCB
.........355344
....33333554.3
..3365555543
.36655555542
.36555555542
3dffffffeed2
3cefeeddddc2
3cdeeddddcc2
3ccddddddcc1
.2ccdddccb1
.2bccccbb1
..22bbbb11
....1111
''',[('round flask of orange liquid','orange','glass orange cork'),('round flask of pink liquid','pink','glass pink cork'),('round flask of yellow liquid','yellow','glass yellow cork')]))
add('tall bottle','holding a drink','glass','the narrow neck pours without spilling',
('tall slim bottle with a cork and liquid up to the shoulder','''
.....DB
....35543
.....4.3
.....4.3
....44.33
...34...32
...3.5...2
...3ffeed2
...3cfedc2
...3cfedc2
...3cedcc2
...3cedcc2
...3cddcb1
...3cccbb1
...1111111
''',[('tall bottle of red liquid','red','glass ruby cork'),('tall bottle of green liquid','green','glass emerald cork'),('tall bottle of yellow oil','yellow','glass topaz cork')]),
('dark glass bottle with a paper label and a cork','''
.....DEB
.....DEB
....25442
.....543
.....543
....25432
...2554432
..255444331
..254444331
..EFFFFEED1
..EFuuuFED1
..EFFuFFED1
..EFuuuEDC1
..EDDDDDCC1
..244443321
...1111111
''',[('green wine bottle with a label','green','green green paper brown'),('brown bottle with a label','brown','brown brown paper black'),('blue bottle with a label','blue','blue blue white blue')]),
('thin glass tube with a cork, half full, lying at an angle','''
............DC
...........EEDB
.........44.EDC
........34..44
.......34...42
......34...42
.....3fffeed2
....3efeedc2
...3efeedc2
..3efeedc2
.3efeedc2
.3eeddc2
.2cddc1
..2111
''',[('glass vial of green liquid','green','glass peridot cork'),('glass vial of blue liquid','blue','glass diamond cork'),('glass vial of red liquid','red','glass red cork')]))
add('jar','keeping food','glass','a wide mouth is easy to reach into',
('wide glass jar with a lid, filled almost to the top','''
...BEFEEDDCB
...CEEDDDCCA
...ABBBBBBAA
..34.5....32
.34.5......32
.3ffffffeeed2
.3efeedddddc2
.3efeedddddc2
.3eeedddddcc2
.3eedddddccc2
.3deddddcccb2
.3ddddccccbb1
..2ccccbbbb1
...11111111
''',[('jar of honey','orange','glass topaz wood'),('jar of strawberry jam','red','glass ruby white'),('jar of green slime','green','glass peridot steel'),('jar of blueberry jam','blue','glass sapphire yellow')]),
('round clay jar with a lid, two handles and a painted band','''
.....2332
....254432
..2244443322
.22.122221.21
.2.25554432.1
.225554443321
..25544444331
.2555444443321
.bdedbbdedbbda
.bbdeedbbdedba
.2444444433321
..24444433321
..23444333321
...23333321
....111111
''',[('clay jar with a white band','orange','clay white'),('blue clay jar with a gold band','blue','blue gold'),('black clay jar with an orange band','black','black orange')]))
add('pouch','carrying small things','leather','the string pulls the neck shut',
('round soft bag tied at the neck with a string','''
...22..22.22
..25522552442
...254244332
...BDEDDCCB
....243321.C
...25544332.C
..2555444332C
.255544444332
.2554444444321
25544444444321
25444444444321
25444444443321
.2444444433321
..23333333321
....11111111
''',[('brown leather pouch','brown','brown brown tan'),('green cloth pouch','green','green brown gold'),('purple cloth bag','purple','purple brown gold')]),
('shoulder bag with a strap, a flap and a metal buckle','''
.....222222
...223....322
..23........32
.23..........31
2255555555544431
2555555554444431
2544444444444331
2444444444443321
2344444444433321
213334BEEB333121
24411BE..EB11331
2444431BE1333321
2444444113333321
2344444433333321
.11111111111111
''',[('leather satchel','brown','brown brown gold'),('gray traveling bag','gray','gray brown silver'),('red shoulder bag','red','red brown gold')]),
('open bag full of round pieces','''
......BB.BBB
....BBEFBEFDB
...BEFDCBDDCBB
...BDDBEFBBEFDB
..2BBBEFDCBDDCB
.25221122112221
.24322222222231
..1244433332211
.255BDEDDCCB321
.2554444444332C
25544444444332C1
2544444444433321
2544444444333321
.23333333333321
..111111111111
''',[('bag of gold coins','brown','brown brown gold'),('sack of apples','tan','tan brown red'),('bag of silver coins','purple','purple brown silver')]))
add('lantern','giving light','metal','glass walls keep the wind off the flame',
('metal lantern with a ring on top and a flame behind glass','''
......23
.....2..2
.....2..2
....255432
..2555544432
..1222222221
...3BBDBBB2
...3BBEDBB2
...3BDFEBB2
...3BDFFDB2
...3CDEEDC2
..1222222221
..2444433321
...11111111
''',[('iron lantern','gray','steel brown flame'),('gold lantern','gold','gold brown flame'),('lantern with a blue flame','blue','black brown diamond'),('copper lantern with a green flame','copper','copper brown peridot')]),
('round paper lantern with dark caps and a tassel','''
......b
.....b.b
....bdddcb
..2233333221
.255444444321
23333333333321
25544FF444431
2554EFFF44431
2333EFFE33221
2544EFFF44431
25444FF444331
22333333322211
.244444443321
..1122222111
....bddccb
.....C..D
''',[('red paper lantern','red','red black gold'),('white paper lantern','white','cream brown red'),('blue paper lantern','blue','blue black gold')]))
add('candle','giving light','wax','the wick burns slowly while the wax melts',
('slim candle standing in a metal dish with a finger ring','''
......E
.....DF
.....EFD
.....EFE
......B
....25542
....25543
....25443
....25443
....24443
....24432.bb
.bde24432bdcb.b
bdeeec11bcccb.b
.bdddddcccba.bb
...aaaaaaaabb
''',[('white candle in a holder','white','wax gold flame'),('red candle in a holder','red','red silver flame'),('blue candle in a holder','blue','blue brass flame')]),
('thick candle with wax running down its side','''
.......E
......EF
......FFD
......EFE
.......B
...2222B2222
..2554444B4432
..2255544443221
..2422222222321
..2544454443321
..2545454344321
..2445444344321
..2434443334221
..2444343333321
.25444443333332
..111111111111
''',[('thick white candle','white','wax brown flame'),('thick purple candle','purple','purple brown flame'),('thick green candle','green','green brown flame')]))

# ---------------------------------------------------------------- natural things
add('feather','writing and arrows','feather','fine barbs grow from a stiff middle shaft',
('long feather with a pale shaft down the middle','''
............22
..........2552
........2255d41
.......2555d431
......2555d4431
.......25d4431
....2255d4431
....255d4431
.....2d441
..225d4431
...2d4431
...d431
..d11
.d
c
''',[('white feather','white','white tan'),('black feather','black','black gray'),('blue feather','blue','blue white'),('red feather','red','red cream')]),
('broad feather with a dark tip, bending to one side','''
..aaa
.accba
.acccba
.abdccca
..2dcccba
..25dcba4
...55d5441
..255d5431
...2555d4431
.....55d44431
....255d4431
......55d331
.......21d11
..........d
...........d
............d
''',[('eagle feather with a dark tip','white','cream brown'),('orange feather with a black tip','orange','orange black'),('green parrot feather with a red tip','green','leaf red')]))
add('bone','building a body','bone','thick ends form the joints',
('one thick bone with a double knob at each end','''
.........22
........2552.22
........25552552
........25555542
.........2555441
........2555431
.......2555431
......2555431
.....2555431
....2555431
.2225554431
25555554431
2555554431
.12244441
...244431
....1111
''',[('large white bone','white','bone'),('old brown bone','brown','tan')]),
('two bones laid across each other','''
..22.......22
.2552.....2552
25554.....25552
255542...255551
.244431.2555531
...24431255431
.....24255431
......255431
.....2554312
....255431442
.222554311441
2555543...14442
25555......44441
.2552.....24441
..22.......241
............1
''',[('crossed bones','white','bone'),('crossed black bones','black','black')]))
add('hide','making leather clothes','leather','it is the skin of an animal, spread out to dry',
('flat skin with four legs and a tail','''
.....2222
22...2552...22
255222544222542
.25555444444431
..255444444431
..25444444431
..25444444431
...254444431
...254444331
..2544444331
..24444443331
.2444444433331
244322333122331
2311.2331..1321
11....231....11
......11
''',[('brown animal hide','brown','brown'),('gray wolf pelt','gray','gray'),('white fur pelt','white','white'),('orange fox pelt','orange','orange')]),
('thick roll of leather tied with a cord, its end showing a spiral','''
..........22222
.......2DC555542
.....225DC555541
...22555DC554441
..233255DC444431
.2344325CB444331
.3422432CB443331
.3424242CB433331
.3422142CB333321
.3444432BA33321
.2333322BA331
..222211A11
''',[('roll of brown leather','brown','brown brown tan'),('roll of tan leather','tan','tan brown brown'),('roll of black leather','black','black brown tan')]))
add('cloth','sewing clothes','cloth','it is woven soft and folds easily',
('stack of cloth folded in three layers with a stripe','''
...22222222222
..2555EE55555442
.2555EE555554442
.255EE5555544431
255EE55555444431
2444444444444321
2333DD3333333221
.122CC222222111
255EE55555444431
2333DD3333333221
.122CC222222111
255EE55554444431
2333DD3333332221
.11111111111111
''',[('folded red cloth','red','red brown gold'),('folded blue cloth','blue','blue brown white'),('folded green cloth','green','green brown cream')]),
('roll of cloth with the loose end hanging down in folds','''
.222222222222
2555555555542332
2555555555423223
2444444444423132
2444444444432221
.22222222222211
.25455444554431
.25455444554431
.25455444554431
.25454444544431
.25444444544331
.24444434443331
.24444434443321
.24433334433321
..22.12222.211
''',[('roll of white cloth','white','white'),('roll of purple cloth','purple','purple'),('roll of yellow cloth','yellow','yellow')]))
add('spool of thread','sewing','thread','thread is wound around the wood so it does not tangle',
('upright wooden spool with thread wound around it and a loose end','''
..bdeeeedccb
.bdeffeeddccb
.accdddddccba
...15554431
...23333221
...155544314
...2333322134
...15554431.4
...23333221.3
...15554431.4
.bdeeeeeddcc4b
.accdddddcccba
..aaaaaaaaaa.34
''',[('spool of red thread','red','red wood'),('spool of blue thread','blue','blue palewood'),('spool of white thread','white','white wood'),('spool of gold thread','gold','gold darkwood')]))
add('crystal','magic and glass making','crystal','crystals grow outward as straight sharp points',
('three pointed crystals growing from a lump of rock','''
.......2
......262
.....25542
.....25442
..2..25442
.262.25431..2
.2542254312262
.2542254312542
..254254325431
..254254325431
..125434314431
..bb254331431bb
.bdcc133143dcb
.bdddccbbcccba
..aabbbaabbaa
''',[('purple crystal cluster','purple','purple gray'),('blue crystal cluster','blue','diamond gray'),('green crystal cluster','green','emerald steel')]),
('five sharp crystals spreading out like a fan','''
........2
.2......262
.262...2542...2
.2542..2542..262
..2542.2542.2542
..25422543225431
...2542543254431
2...25425425431
2622225425425431
.25554325254431
..124454344331
....1224333211
......111111
''',[('pink crystal cluster','pink','pink'),('yellow crystal cluster','yellow','topaz'),('red crystal cluster','red','ruby')]))
add('cut gem','jewellery','gem','flat cut faces throw the light back',
('round brilliant cut with a flat top and a pointed base','''
...2222222222
..256544445432
.25565444454331
2555554444433321
1333322222222111
.145543333322221
..1455433332221
...1454333221
....14543221
.....143321
......1421
.......11
''',[('brilliant-cut ruby','red','ruby','ruby'),('brilliant-cut diamond','blue','diamond','diamond'),('brilliant-cut amethyst','purple','purple','amethyst')]),
('long step cut with straight edges and cut corners, lying at an angle','''
........22222
.......2555552
......255555321
.....25555443321
....255664443321
...2556644443221
..2555644442221
.25554444432221
.2553444432221
.243344432221
.24333332221
.2333322221
..1122221
...11111
''',[('emerald-cut sapphire','blue','sapphire','sapphire'),('emerald-cut emerald','green','emerald','emerald'),('emerald-cut topaz','yellow','topaz','topaz')]),
('teardrop cut, pointed at the top and round below','''
.......2
......252
......2531
.....25531
.....255331
....25543331
...255443331
..25544443331
.2554664443331
.2554644443221
.2544444433221
.2444444332221
..23333322221
...233222211
....111111
''',[('teardrop-cut ruby','red','ruby','ruby'),('teardrop-cut opal','white','opal','opal'),('teardrop-cut peridot','green','peridot','peridot')]))
add('seeds','growing plants','plant','each one holds a small new plant',
('six loose teardrop-shaped seeds','''
...2......22
..2e4....2e42
..2431..2e431
..2441..2431
...11....11..2
22..........2e4
2e42...22...2431
2e431.2e42..2441
.2431.2e431..11
..11..24431
....2..111..22
...2e4.....2e42
...2431...2e431
...2441...2431
....11.....11
''',[('sunflower seeds','black','black white'),('pumpkin seeds','white','cream white'),('brown seeds','brown','brown tan'),('green seeds','green','leaf stem')]),
('small heap of seeds with a few that rolled away','''
......222
....2254122
...2541254254
..254125412541
.25412541254125
.12541254125411
2541254125412541
1254125412541251
.11.254.11.111
.....11..254
..254.....11
...11
''',[('pile of brown seeds','brown','brown'),('pile of yellow seeds','yellow','yellow')]))
add('mushroom','cooking and potions','mushroom','the wide cap sheds rain and drops spores',
('round cap with pale spots on a thick stem','''
.....22222
...225554422
..2555ff44432
.2555fff444332
.2ff44444444f21
2fff444ff44ff321
24f4444fff443321
2344444fff433321
.12222333322221
..11cdedccb11
.....ceddb
.....ceddb
....ceeddcb
....ceedddb
.....aaaaa
''',[('red mushroom with white spots','red','red cream'),('blue mushroom with pale spots','blue','blue white'),('brown mushroom','brown','brown tan')]),
('one tall and one small mushroom with gills under the caps','''
......2222
....22554422
...2555444332
..255444444332
..1bdbdbdbdba1
....aacedaa
......ced
......ced...22
.2222.cedb22542
255432ced.254432
1bdba1ced.1bdba1
..cd..ced...cd
..cd.ceddb..cd
..cddceedbcdd
...aaaaaaaaa
''',[('tan mushrooms','tan','tan cream'),('purple mushrooms','purple','purple white'),('orange mushrooms','orange','orange cream')]))
add('leaf','plants and dyes','plant','veins carry water from the stem',
('broad smooth leaf with a light middle vein','''
..........22222
.......225555c2
.....2255555c42
....2555c55c441
...25555c5c3441
..2555555c4331
..255c55c44331
..2555cc44331
..2555c44431
..255c334431
..25c444331
..2c333311
..c1111
.c
b
''',[('green leaf','green','leaf stem'),('yellow autumn leaf','yellow','yellow orange'),('dark green leaf','green','green leaf')]),
('leaf with five pointed lobes on a thin stalk','''
.......2
......252
..2..25542..2
..52.25c42.242
.255225c4224431
2255555c4444431
.2c5555c444c431
..25c55c44c431
...255cccc4431
..25555c444431
..2222cc42222
......1c1
.......c
.......b
''',[('red maple leaf','red','red orange'),('orange maple leaf','orange','orange brown'),('green maple leaf','green','leaf stem')]))
add('flower','decoration and dyes','plant','bright petals call the bees',
('open flower with eight petals around a yellow middle','''
.....222
..22.252.22
..252252252
...25545542
.2225EFE5222
.2555FED4442
.2224EDC4222
...24444442
..242242242
..22.242.22
......c
..bb..c
..bedbc.bb
...bddcdeb
......cdb
......b
''',[('white daisy','white','white stem yellow'),('pink flower','pink','pink stem yellow'),('blue flower','blue','blue stem yellow')]),
('closed cup-shaped flower on a stalk with long leaves','''
...2...2...2
...25.252.42
..2552552442
..2555454431
..2555544431
..2455544431
..2445444331
...24444331
....11c11
......c
.b....c...b
.bd...c..db
.bed..c.dcb
..bed.cdcb
...beecdb
....bbcb
''',[('red tulip','red','red stem'),('yellow tulip','yellow','yellow stem'),('purple tulip','purple','purple stem')]))
add('egg','baking and hatching','egg','a thin hard shell keeps the inside safe',
('smooth upright egg','''
.....222
...2255432
...2555443
..255654432
..256554432
.25555544331
.25555444331
.25554444331
.25544444321
.24544443321
.24444433321
..244433321
...1333321
....11111
''',[('brown egg','brown','clay')]),
('two eggs lying in a round nest of twigs','''
.....2222
....255542222
...25555425542
...255554255542
...2555442555442
.cb25544325544bc
cdebdbb3bdbb3edc
bcdeedbdeedbdecb
.bdbceedbceedbdb
.bcdeebcdebcdcbb
..bcbddcbddcbcb
...bbccbbccbb
.....bbbbbb
''',[('white eggs in a nest','white','white wood'),('blue eggs in a nest','blue','diamond wood')]),
('egg lying at an angle with round spots','''
.........2222
......2225dd42
....225555dd442
...25ddd555d431
..2555dd5554431
..2555555544431
.25d5555ddd4431
.2dd5544ddd4331
.2dd5444444d31
.2454444444d31
.144dd44443331
..14ddd433331
...113333311
.....1111
''',[('white egg with brown spots','white','cream brown'),('green egg with dark spots','green','leaf green'),('purple egg with yellow spots','purple','purple yellow')]))
add('claw','trophy and tool making','claw','the curve and sharp point hold on to things',
('curved claw that ends in a sharp point','''
.......2222
.....22555432
...22555444431
..25554444431
..25554443331
.25544333111
.2544311
.25431
.25431
.2431
.2431
..241
..2431
...231
....1
''',[('black claw','black','black'),('bone claw','white','bone'),('red dragon claw','red','red')]))
add('tooth','trophy and tool making','tooth','it is hard and pointed so it can bite',
('three-cornered tooth, wide at the top, with a rough two-part root','''
.bb.......bb
bdecb...bbdcb
bdddccbccdccba
.bddddddccccba
.222bbccbb2221
2555222222544431
.25555555544431
...2555554431
....25555431
....2555431
.....255431
.....25431
......2431
......231
.......1
''',[('shark tooth','white','white tan'),('dragon tooth','white','bone garnet')]),
('long curved fang hanging from a cord','''
BC.........CB
.CB.......CB
..CB.....CB
...CDBBBDC
....2DDC2
...2555431
...2555431
...2555431
...2555431
...255431
...255431
....25431
....25431
.....2531
......231
.......1
''',[('fang on a cord','white','bone brown brown'),('black fang on a red cord','black','black brown red')]))

# ---------------------------------------------------------------- food: fruit and vegetables
add('apple','eating','fruit','it hangs from a short stem and has thin shiny skin',
('round fruit with a dip at the top, a stem and one leaf','''
........ddc
......B.deec
......B.cdb
..2222BB2222
.255542144432
25665554444432
25655544444431
25555444444431
25554444444331
24544444443331
.244444444331
.244444443331
..2344443332
...233123321
....11..11
''',[('red apple','red','applered leaf wood'),('green apple','green','applegreen leaf wood'),('yellow apple','yellow','yellow leaf wood')]),
('fruit with a bite taken out, showing pale flesh','''
......B
......BB
...222.B.222
..25552234442
.256555444443x
.25555444444yz
.2555444444zz
.255544444yz
.245444444yzz
.244444444xyzy
.2444444443xyy1
..244444433xx31
..234444333331
...2333123321
....111..11
''',[('bitten red apple','red','applered leaf wood cream'),('bitten green apple','green','applegreen leaf wood white')]))
add('pear','eating','fruit','it is narrow at the stem and wide at the bottom',
('standing fruit with a narrow neck, a stem and a leaf','''
.......B
......BC.dd
......Bdeec
.....222cb
....25542
....25543
...2555431
...25554431
..2565544431
.256555444431
.255554444331
.255544444331
.245444443331
..2444443331
...233333211
....11111
''',[('green pear','green','applegreen leaf wood'),('yellow pear','yellow','yellow leaf wood')]),
('fruit lying on its side with the stem at the upper right','''
...........BB
..........BB
.......2222
......2554321
......2555431
...2222555431
..25555554431
.256655554441
25655555444431
25555554444431
25555444444331
2455444444331
.244444443331
..2333333311
...1111111
''',[('brown pear','brown','tan leaf wood'),('ripe green pear','green','applegreen leaf wood')]))
add('orange','eating','fruit','it has a thick peel and juicy parts inside',
('round fruit with a dimpled peel and a leaf','''
........cddd
......bceeed
...2222bcd2
..25554b4442
.2565555444432
.2655545544431
25555555444431
25455554444341
25555444444431
25554444434431
24544444444331
.2444434443331
.244444444331
..2343443331
...12333321
.....1111
''',[('orange','orange','orange leaf'),('lime','green','applegreen leaf'),('grapefruit','pink','peach leaf')]),
('fruit cut in half, showing a ring of juicy segments','''
....33333
..33eeeee33
.3ee55e54ee3
.3ee55e44ee3
3e55e5e4e44e2
3e555eee444e2
3eeeeeeeeeee2
3e444eee333e2
3e44e4e3e33e2
.2ee44e33ee2
.2ee44e33ee2
..22eeeee22
....22222
''',[('orange cut in half','orange','orange cream'),('blood orange cut in half','red','ruby cream'),('lime cut in half','green','applegreen white')]))
add('lemon','eating and drinks','fruit','it is pointed at both ends and full of sour juice',
('oval fruit with a pointed end, a leaf at the other end','''
..........cdd
........cdeeed
.........cddc
....222222b22
..225555555442
.25665555544432
2565555555444431
2555555554444431
.255555544444331
.25555444444331
..2544444443311
2.24444443331
2443333331
.22111
''',[('lemon','yellow','yellow leaf'),('ripe lime','green','applegreen green')]),
('half-moon slice with three juicy parts','''
2eeeeeeeeeeeee2
2e5555eee4444e2
2e555e5e4e444e2
2e55e55e44e44e2
.2ee555e444ee2
.22e555e444e22
..22eeeeeee22
....2222222
''',[('slice of lemon','yellow','yellow cream'),('slice of lime','green','applegreen white'),('slice of orange','orange','orange cream')]))
add('plum','eating','fruit','smooth skin with one long crease',
('round smooth fruit with a crease and a short stem','''
........bb
.......bc
...2221b222
..2555214442
.256555214443
.2655552144431
25555552144431
25555542144431
25555421444431
25554421444331
.2444214443331
.244421444331
..2442144331
...22143321
.....1111
''',[('purple plum','purple','plum brown'),('red plum','red','garnet brown'),('peach','orange','peach brown')]),
('two small fruits side by side under a leaf','''
......B.cddd
......Bceeedc
.....BBdddc
.222B..B
2554422.B
256544312B22
2554443255442
254444325654431
244444325544431
244443325444431
.24433125444431
..1111.24444331
........244331
.........1111
''',[('two purple plums','purple','plum leaf wood'),('two yellow plums','yellow','topaz leaf wood')]))
add('cherries','eating','fruit','two fruits often grow from one stem',
('two round fruits hanging from long joined stems','''
..........CB
........CCB
......CC.CB.dd
.....C...C.deed
....C....C.cdc
...C.....C
.22C22...C
2551442..C
2564443122C22
25544432551442
24444332564443
.2443322554443
..1111.2444433
.......2444433
........22222
''',[('red cherries','red','applered leaf stem'),('black cherries','purple','plum leaf stem'),('yellow cherries','yellow','topaz leaf stem')]),
('three round fruits on stems that meet at the top','''
......CCC
......CCC.dd
.....C.C.Cdeed
....C..C..Ccdc
...C...C...C
...C...C...C
..C....C....C
.2C2...C...2C2
25542..C..25542
25441.2C2.25441
244312554224431
.111.25441.111
.....24431
......111
''',[('bunch of red cherries','red','applered leaf stem'),('bunch of dark cherries','red','garnet leaf stem')]))
add('grapes','eating and wine','fruit','many small round fruits share one stem',
('six big grapes in a hanging triangle under two leaves','''
.......B
..ddd..B.ddd
.deeed.B.deeed
..cddc.B.cddc
..22.c22c.22
.254225422542
.243124312431
..1122112211
...25422542
...24312431
....112211
.....2542
.....2431
......11
''',[('purple grapes','purple','purple leaf wood'),('green grapes','green','applegreen leaf wood'),('red grapes','red','garnet leaf wood')]),
('long bunch of many small grapes lying at an angle','''
...........BB
.......dd.BB
......deedB2
.....cdd254254
.....2542442431
...25424312541
..2542431254243
..24312542431
.254254243125
.2431243125431
2542542542431
24312431243
.112542431
...24311
....11
''',[('bunch of blue grapes','blue','sapphire leaf wood'),('bunch of white grapes','green','peridot leaf wood')]))
add('berry','eating','fruit','small soft fruits full of juice',
('three round berries with little crowns and a leaf','''
.......dd
.....22deed
....2542ddeec
...255554cddb
...25411431
...25411431
.2222444331222
255542331255442
2555443125554431
2541143125411431
2541143125411431
.244431.2444431
..1111..133331
.........1111
''',[('blueberries','blue','blue leaf'),('red currants','red','applered leaf'),('black currants','purple','plum leaf')]),
('heart-shaped berry with yellow seeds and a green top','''
.......d
...dd..d..dd
...cedddddec
.22bcdededcb22
2555bcbdbcb4442
25E555b4b44E431
255554E44444431
255554444444331
.2E54444E44E31
.25554444444331
..255E4444331
..2454444E331
...244E44331
....2444331
.....24331
......111
''',[('strawberry','red','applered leaf yellow'),('white strawberry','white','cream leaf red')]),
('berry made of many tiny round beads with a green top','''
......d
...dd.d.dd
...cedddec
..22cbdbc22
.2542254254
.2431243124
2542542542542
2431243124311
2542542542542
.24312431243
.2542542541
..243124311
..25425421
...243121
....1111
''',[('raspberry','red','berry leaf'),('blackberry','black','plum leaf'),('golden raspberry','yellow','topaz leaf')]))
add('banana','eating','fruit','it bends toward the light as it grows',
('one curved fruit with dark ends','''
............bb
...........2cb
...........252
..........2551
..........2541
.........25541
........255431
.......2555431
.2...225554431
bb222555554431
bc555555544431
.2444444444331
..23333333311
...111111111
''',[('banana','yellow','yellow brown'),('green banana','green','peridot brown'),('red banana','red','garnet brown')]),
('three curved fruits joined at the top','''
..........bb
.........bccb
........25b542
.......25525442
......2552542542
.....25542542431
....255425542431
...2554255412431
..25542554312431
.2554255431.2431
2554255431.25431
b4425431..b2431
.b1b331...b331
...b1
''',[('bunch of bananas','yellow','yellow brown'),('bunch of green bananas','green','peridot brown')]))
add('carrot','eating','vegetable','the root stores food for the green leaves',
('pointed root standing upright with leafy greens on top','''
.d...d...d
.cd.de..dc
..cdddedcb
...cdedcb
...22cb22
..255544431
..255444331
..221444431
..255443331
...255411
...2512431
...255431
....24431
....2431
.....231
.....11
''',[('carrot','orange','orange leaf'),('purple carrot','purple','plum leaf')]),
('three thin roots tied together under their greens','''
...d..d..d
.d.dd.d.dd.d
.cd.deded.dc
..cdddedddc
...cdcdcdb
...BCDDCBA
..2243224322
.254.2542.2431
.254.2542.2431
2541.2541..2431
2431.2541..2431
241..2431...241
241..2431...241
21....241....21
1.....21......1
''',[('bunch of carrots','orange','orange leaf tan'),('bunch of white parsnips','white','cream leaf tan')]))
add('onion','cooking','vegetable','it grows in thin layers, one around the other',
('round bulb with papery streaks, a pointed tip and small roots','''
.......2
......252
......2541
.....25542
...2255442322
..255524443321
.25554524343331
.25545444434431
.25545444443431
.25545444443431
.24454444443431
..245444434331
..234544343321
...2233333211
......bcb
.....b.c.b
''',[('yellow onion','brown','amber bone'),('red onion','purple','berry bone')]),
('bulb cut in half, showing rings','''
..........22
.........2532
.....222244321
...22eeeeec321
..2eecccceec321
.2eeceeeeceec321
.2ecedccdecec321
2eececeeececec21
2eceecedeceec321
2eceeceececec321
2eecedccdecec21
.2eeceeeecec321
.2eecccceec321
..2eeeeeec321
...22222211
''',[('onion cut in half','brown','amber white'),('red onion cut in half','purple','berry pinkw')]),
('small white bulb with long green leaves','''
..........dd..d
........d.deddc
........dddedc
.........deddcd
........dedcddec
.......deddedc
......dedcdc
.....5edcbc
....55dcb
...2554c
..255442
.2655443
.2555431
.2444431
b.23331
.b.b11
''',[('spring onion','white','white leaf'),('red spring onion','red','berry leaf')]))
add('tomato','cooking','vegetable','soft juicy fruit under a green star of leaves',
('wide round fruit with a green star of leaves on top','''
.......cd
...dd..cb..dd
...cedddddedc
.222bcdedcb222
25555cbdbc4442
2565553c34444432
2565554444444431
2555554444444431
2555544444444331
2555444444444331
2454444444443331
.24444444443331
.23444444333331
..12333333321
....1111111
''',[('red tomato','red','applered leaf'),('yellow tomato','yellow','yellow leaf'),('green tomato','green','applegreen green')]),
('fruit cut in half, showing seeds in four soft pockets','''
.....33333
...335555533
..3555ddd5554
.35555dfd55542
.35dd55d55dd42
35dfd55555dfd42
35ddfd545dfdd42
35dfd55555dfd42
.35dd5ddd5dd42
.3555dfdfd5442
.35555ddd54442
..35555555442
...224444422
.....22222
''',[('tomato cut in half','red','applered peach'),('yellow tomato cut in half','yellow','topaz yellow')]))
add('corn','cooking','vegetable','rows of kernels grow inside green leaves',
('upright cob with rows of kernels between two green leaves','''
......222
.....25452
....2545431
....2454341
....2545431
.c..2454341..c
.dc.2545431.cb
.ddc2454341cdb
.ceed545431ddb
..cedc4543cdcb
..cdedc53cddb
...cdedccddcb
...bcdedcdcb
....bcdddcb
.....bbcbb
......bb
''',[('corn on the cob','yellow','yellow leaf'),('blue corn','blue','sapphire leaf')]),
('cob lying at an angle with the leaves peeled back','''
...........2222
.........225452
........2454542
.......25454431
......254544431
.....254544431
....254544431
...d54544431
..de4544431cb
.deed44431cdcb
.cdeed331cddb
..cdeedccddb
.d.cdeedddb
deddcddddb
.ccdddbbb
..bbb
''',[('peeled corn','yellow','topaz leaf'),('peeled red corn','red','garnet leaf')]))

# ---------------------------------------------------------------- food: baked, cooked, meat and fish
add('bread','eating','bread','the crust turns brown in the oven',
('tall loaf with a rounded top and a pale cut end','''
.....2222222
...22555555542
..2555555555442
.222225555544421
2eeee22555444431
2eeeeee254444431
.2eeed2444444431
.2eeeed244444331
.2eeeed244443331
.2ededd24443331
.2eeedd24433331
.2deddd2433331
.2ddddc233331
..222222111
''',[('loaf of bread','brown','crust cream'),('loaf of dark rye bread','brown','brown tan')]),
('round loaf with a cross cut into the crust','''
.....222222
...2255eeb542
..25554ed54442
.25554beb544432
.2eeb4bed4deeb1
25eeeeeeeeeeeb31
255bbbbeebbb4431
254444beeb444431
244444beeb444331
244444deb4443331
.13444444443331
..11333333321
....11111111
''',[('round bread loaf','brown','crust cream'),('round brown bread','brown','brown cream')]),
('long thin loaf with slanted cuts','''
............222
..........22552
.........2ee542
........255ee431
.......2ee54431
......255ee431
.....2ee54431
....255ee431
...2ee54431
..255ee431
.2ee54431
2555e431
2544431
.23331
..11
''',[('baguette','brown','crust cream'),('dark baguette','brown','brown tan')]))
add('cheese wedge','eating','cheese','it was cut out of a round cheese and has holes from gas bubbles',
('three-cornered piece with round holes and rind at the thick end','''
..........2222c
.......2225555dc
....2225555555dc
.2225555555555dc
25555555555555dc
24444444444444cb
24411444444444cb
24122144411444cb
24122144122144cb
24411444122144cb
24444411411444cb
24444412244444cb
13333331133333cb
.1111111111111b
''',[('cheese wedge','yellow','cheese topaz'),('orange cheddar cheese wedge','orange','orange red'),('white cheese wedge','white','cream white')]),
('wedge with its point toward you and holes on both sides','''
....222222
..2255555522
.255555555552
45555555555554
34455555555442
333455555542b2
3bb345555422b2
3bb33455422222
333333442bb222
13b33332bb221
.11333322b2111
...13b32221
....133221
.....1111
''',[('piece of yellow cheese','yellow','cheese cheese'),('piece of blue cheese','white','cream sapphire')]))
add('cheese wheel','eating','cheese','cheese is pressed in a round mould to ripen',
('whole round cheese with a flat top and a thick rind','''
.....222222
..225555555442
.25555555554443
255555555555444
255555555554443
b25555555444442b
bdc2255544422bba
deeddccccccccbba
deeedddcccccbbba
deeddddcccccbbba
cdeddddcccccbbba
.bcdddccccccbba
...bbccccbbba
.....aaaaaa
''',[('cheese wheel','yellow','cheese topaz'),('white cheese wheel','white','white cream')]),
('round cheese in a coloured rind with one piece cut out','''
.....ccccccc
...cceeeeeedcc
.cceeeeeeeddddd
.ceeeeeeeedddddc
ceeeeeee45555444
cceeeee334444444
cdceeeee33441144
cddceee333412214
cdddcc3331441144
cdddcc3133444443
.cddcc3332222222
..ccdc3331
...ccb331
.....b11
''',[('red cheese wheel with a piece cut out','red','cheese red'),('green cheese wheel with a piece cut out','green','cream leaf')]))
add('pie','eating','pastry','a crisp crust holds the soft filling',
('whole round pie with a lattice crust over the filling, in a tin','''
....22222222
..2254545454422
.25ee5ee5ee5ed52
254dd5dd5dd5dd42
2555555555555543
25ee5ee5ee5ee543
24dd5dd5dd5dd433
2445555555555433
.24454d54d544331
.A2444444443321A
.BD222222222BCA
..BDDCCCCCCBBA
...ABBBBBBBAA
''',[('cherry pie','red','crust ruby steel'),('blueberry pie','blue','crust sapphire steel'),('apple pie','yellow','crust topaz steel')]),
('one slice of pie with a crust on top and filling showing at the side','''
...........222
........2255542
.....2255555443
..22555355553441
2255553555553441
2444444444444431
bfeddeddeddd4431
.bfeddedddcd4431
.beddeddddcdc431
.2beddddcdccb331
..24444444444331
...1111111111111
''',[('slice of cherry pie','red','crust ruby'),('slice of pumpkin pie','orange','crust orange'),('slice of blueberry pie','blue','crust sapphire')]))
add('slice of cake','eating','cake','soft cake is stacked in layers with cream between',
('three-cornered slice with frosting, a cream layer and a cherry on top','''
.........BDB
.........DECB
......ddfBCBfe
...ddffffffffeed
.dffffffffffffec
dfffffffffffeeec
deefeefeeefeeeec
25e445e544e44edc
25444444444444ec
ceeeeeeeeeeeeeec
25445444445444ec
24444445444444dc
23343333433333dc
.11111111111111b
''',[('slice of white cake with a cherry','white','sponge white ruby'),('slice of chocolate cake with a cherry','brown','brown choco ruby'),('slice of strawberry cake','pink','sponge pink ruby')]),
('square piece of layered cake with a strawberry on top','''
......BDC
......DEDB
......CDCB
.....ffBCBff
....fffffffff
..ffffffffffff
.eeffffffffffcc
.55eeffffffcc33
.4455eeffcc3322
.ff4455ec3322dd
.44ff445322dd22
.3344ff42dd2211
...3344fd2211
.....3342211
.......311
''',[('piece of layer cake with a strawberry','white','sponge cream applered'),('piece of red velvet cake','red','red white applered'),('piece of green tea cake','green','leaf cream applered')]))
add('cookie','eating','pastry','it is baked flat until the edge is crisp',
('round cookie with dark chips and a bite taken out','''
....222222
..22555552
.2555cb552
.255bba55422.22
2555ba555554242
25555555cb555431
2cb55555ba544431
2ba555554444cb31
25555cb54444ba31
24555ba444444431
.2444444cb44431
.124cb44ba4431
..114ba4443311
....11111111
''',[('chocolate chip cookie','brown','cookie choco'),('chocolate cookie with white chips','brown','choco cream')]),
('cookie shaped like a little man with icing buttons','''
.....2222
....255542
....2b5b42
....255542
....25dd42
.22225554222
255555444455542
2d555fd444444d31
.1115544441111
....25fd431
...25555431
...25554431
..2554.24431
..2f42..2f31
..2221..2111
''',[('gingerbread man','brown','cookie white'),('gingerbread man with red icing','brown','crust red')]),
('round cookie with icing and coloured sprinkles','''
.....22222
...22fffff42
..2ffeffffff42
.2ffDDffxfffe31
.2ffffffxffDe431
2fxfffffffffDe31
2fxffDDffffffe31
2ffffffffxxffe31
2efDffxffffffe31
24eDffxffDDfe431
.24effffffffe431
.244eeexxfee431
..2444eeee4431
...123333331
.....11111
''',[('pink iced cookie with sprinkles','pink','cookie pink blue yellow'),('white iced cookie with sprinkles','white','cookie white red leaf')]))
add('raw fish','cooking','fish','it was just caught and is still shiny',
('slim fish lying at an angle, head at the upper right','''
..........2222
........2255542
......E25555u541
....DE25554344d1
...CD25554434d1
...C2555544dd1
...25545544d1
...2554544d1.D
...255454d1DC
D..25444d1DC
DD.24431.C
CDD24431
.CDD231
..CDEDDD
....CCDDC
''',[('raw salmon','pink','coral cream coral black'),('raw trout','green','jade cream tan black'),('raw mackerel','blue','steel white cobalt black')]),
('deep-bodied fish seen from the side with a forked tail','''
......CDDC
....CDEDDDC
...2222222....CC
.2255555442..CD
255555554432CDDC
2u5545454543DDC
2z5554545443332C
25545454543322DC
.2deeedddd32.DDC
..1ddeeddc1...CD
...1cDDcc1
.....CDC
''',[('raw cod','brown','tan cream brown black'),('goldfish','orange','orange cream orange black'),('raw blue fish','blue','blue cream yellow black')]))
add('cooked fish','eating','fish','the skin browns over the fire',
('whole browned fish with dark grill marks','''
.....222222
...22555b542
..25555b555b42CC
.25u55b555b544DC
25555b555b5543DC
2455b555b555b3DC
.24b444b444b32CD
..2444b444b32.CC
...22333333221
.....222222
''',[('cooked fish','brown','crust cream brown white'),('cooked salmon','orange','roast peach brown white')]),
('roasted fish on a wooden stick','''
.............CB
............CDB
.......2222CDB
.....2255542B
....2555z541
...2555u5541
..255b555431
..2555b55431
.25b555b5431
.255b554431
.2455b5431
.244554311
..24431
242CDB1
144DB241
.1CB1.11
''',[('fish on a stick','brown','roast cream wood black'),('trout on a stick','brown','brown tan palewood white')]))
add('raw steak','cooking','meat','the meat is red because it is not cooked yet',
('thick cut with a white bone down the middle and a rim of fat','''
....ccccccc
..ccdeeeeeddc
.cde55554f444dc
.ce555554f4444dc
cde55f544f44444c
ce5555444f44f44c
ce5f55544f4444dc
ce5555f44fe444dc
cde555544fe33dc
.ce5f544444edc
.cde5555f44ec
..cde544444ec
...cde3444ec
....bcdeedcb
......bbbb
''',[('raw steak with a bone','red','beef cream'),('raw pork chop with a bone','pink','pinkmeat cream')]),
('oval cut with thin white lines of fat through the meat','''
........cccc
......cceeedc2
....cceee5555442
...ceee55e555442
..cee55555e54441
.cee55e5555e4441
.ce55555e5554431
ce555e55554e4431
ce5555e544e44431
ce55555544444331
.c54444e4444331
.12444444333311
..11333333311
....1111111
''',[('raw beef steak','red','beef cream'),('raw venison steak','red','garnet pinkw')]))
add('cooked steak','eating','meat','fire turns the meat brown and leaves dark grill marks',
('oval steak with dark slanted grill marks','''
........22222
.....2225555542
...2255b555b5442
..2555bb55bb5441
.2555bb55bb54431
.255bb55bb554431
255bb55bb5544b31
25bb55bb5544bb31
25b555b5544bb431
255554b444bb4331
.24444444b443311
..2333333333311
...11111111111
''',[('cooked steak','brown','brown choco'),('well done steak','black','choco black')]),
('thick steak cut open, pink inside with a brown crust','''
.......2222222
.....2255555442
...2255b555b5542
..2555b555b55441
.2555b555b554431
.222222555544431
2dddddc225544431
2deeeedc22544331
2deffeedc2244331
2ddeeeeddc224331
.2cddddddc22331
..22cccccc2231
....222222211
''',[('sliced steak','brown','brown peach'),('sliced roast beef','brown','roast pinkmeat')]))
add('drumstick','eating','meat','the bone makes a handle for eating',
('thick rounded meat with a bone sticking out at the lower left','''
........22222
......225555442
.....25565555442
....256655554443
....255655544443
...2555555444443
...2555554444433
...2455544444331
...2444444333311
....24444333311
....c2333311
...dec1111
.dddec
defedb
ceedb
.cbb
''',[('roasted drumstick','brown','roast bone'),('raw drumstick','pink','pinkmeat bone'),('fried drumstick','yellow','crust bone')]),
('leg of meat standing up with the bone on top','''
.....cd.dc
.....deedc
......edc
......edb
.....2ec1
....255541
...25565441
..2556554431
..2565554431
.256555544431
.255555444441
.255554444431
.245544444331
..2444443331
...13333331
....111111
''',[('turkey leg','brown','crust bone'),('leg of mutton','brown','brown bone')]))
add('bowl of soup','eating','soup','a deep bowl keeps the soup warm',
('round bowl filled to the rim, with bits floating on top','''
....CCCCCCC
..CC5555554CC
.C55ee55455444C
C5555ed5544e444B
DC544444d44ed4CB
DECC4444444CCBBA
CEDDCCCCCCCBBBBA
CDEDDDDDCCCCBBBA
.CDDDDDCCCCBBBA
.BCDDDCCCCBBBBA
..ABCCCCCBBBAA
....ABBBBBAA
....BCCCCBBA
.....AAAAAA
''',[('bowl of tomato soup','red','applered cream wood'),('bowl of pumpkin soup','orange','orange cream wood'),('bowl of pea soup','green','leaf applegreen wood'),('bowl of beet soup','purple','berry white palewood')]),
('wide bowl of thick stew with a spoon standing in it','''
.............xy
............xyw
...........xyw
...........xw
..CCCCCCCCxyCC
.C5ee55d5xw544C
C55ed5555w5ee44B
CC54455d544ed4CB
CECC4444d444CCBA
CFEDCCCCCCCCCBBA
.CEEDDDDDCCCBBA
.BDEDDDDCCCCBBA
..BCDDDCCCCBBA
...ABBCCCBBBA
.....AAAAAA
''',[('bowl of beef stew','brown','brown carrotc white silver'),('bowl of vegetable stew','yellow','topaz leaf blue silver'),('bowl of mushroom stew','tan','tan cream clay wood'),('bowl of fish stew','white','cream coral blue silver')]))
add('sandwich','eating','bread','two pieces of bread hold the filling',
('three-cornered half of a sandwich with green, red and yellow layers','''
...........22
.........22552
.......22555542
.....2255555542
...2255555555542
.225555555555552
2555555555555554
3444444444444443
.dedcddedcdedcdd
.BDDDCDDDDCDDDB
.zzzyzzzzyzzzyz
3555555555555543
2444444444444431
.11111111111111
''',[('sandwich','tan','toast leaf applered cheese'),('ham sandwich','pink','toast applegreen pinkmeat cheese'),('sandwich on dark bread','brown','brown leaf applered cheese')]),
('round bun with seeds on top and a filling in the middle','''
.....222222
...2255555542
..2555z555z542
.255z555z555441
.2555555555z4431
255z55z555544431
2444444444443331
.cedcdedcdedcdcb
bCDDDDDDDDDCCCBb
.BCCCCCCCCCBBBA
.zyzzzyzzyyzzyx
24y4444yy444x331
2444444444444331
.23333333333311
..111111111111
''',[('sandwich in a round bun','brown','crust applegreen beef cheese'),('burger with a dark patty','brown','crust leaf choco cheese')]))
add('shrimp','cooking','seafood','its body is made of rings that curl',
('curled body with rings, thin legs and long feelers','''
c.....222222
.c..2255545442
..c25b554354442
cc2555431134431
..22441c.c.24443
....11c.c..c2443
...........25431
..........c25431
...22...22254431
..2552.25454431
.25455255444331
2555434433331
.2555433111
..24521
...22
''',[('raw shrimp','gray','shrimpgray gray'),('cooked shrimp','orange','coral red')]),
('straight crispy shrimp with a red tail','''
..........CC.CC
.........CEDCED
..........CEDDC
.........22CDC
........255421
......2255442
.....25565431
...2256554431
..25565545431
.25655455431
.2556554431
25554545431
2545544331
.24443311
..11111
''',[('fried shrimp','yellow','crust brown applered'),('golden fried shrimp','orange','amber brown coral')]))

if __name__=='__main__':
    O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True); n=collections.Counter()
    for t in textures(): Image.fromarray(t['px']).save(O/f"{t['name'].replace(' ','_')}_{n[t['name']]}.png"); n[t['name']]+=1
    print(sum(n.values()))
