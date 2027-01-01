"""Our own shapes in twenty more materials and some eighty everyday words, so that an unusual material keeps our shape.   python variants.py
Round 13 learned thousands of new subjects, and a word our pictures never used ("coral boots") then pulled the picture over to the new ones. These are the drawings of
synth2.py and crafting.py in new colors, nothing else. The words in HELD are never drawn on any of these shapes: they test whether it works for a material the model has not seen."""
import json
import numpy as np
from crafting import main,paint,speckle,T,MASK
from synth2 import tool,stick,TOOLS
NEW={'opal':(206,224,226),'citrine':(240,190,70),'jasper':(170,70,50),'agate':(190,122,92),'ice':(150,196,240),'slime':(112,190,92),'honey':(240,170,50),'magma':(220,100,34),'bamboo':(206,184,84),'candy':(240,130,170),
 'chocolate':(96,58,38),'prismarine':(100,176,156),'netherite':(72,62,66),'adamantine':(60,140,110),'orichalcum':(214,120,60),'shadow':(54,44,74),'blood':(140,20,28),'ebony':(48,42,46),'sculk':(16,74,86),'ender':(30,128,112)}
THINGS={'strawberry':(214,48,58),'banana':(246,214,80),'lemon':(248,228,70),'lime':(146,204,60),'blueberry':(70,90,170),'grape':(118,64,150),'cherry':(178,28,48),'peach':(246,178,130),'plum':(112,46,96),'potato':(198,160,96),'tomato':(208,54,40),'beetroot':(140,30,70),'corn':(240,202,82),
 'mushroom':(178,140,112),'rose':(206,44,72),'tulip':(226,86,110),'lavender':(160,132,206),'vine':(70,120,50),'leaf':(88,150,62),'hay':(206,176,70),'wheat':(220,186,98),'bread':(196,138,74),'cheese':(244,200,84),'butter':(248,226,136),'milk':(240,240,234),'egg':(236,218,186),'bacon':(190,84,72),'meat':(170,66,60),
 'cookie':(186,126,70),'caramel':(200,128,50),'sugar':(238,238,242),'bubblegum':(246,140,188),'jelly':(214,60,110),'cake':(244,214,190),'feather':(226,224,216),'wool':(226,226,222),'silk':(232,220,228),'rope':(178,142,90),'paper':(228,224,208),'cardboard':(184,142,96),'brick':(168,84,66),'sand':(222,206,158),'mud':(104,78,58),
 'dirt':(134,96,66),'clay':(160,166,178),'terracotta':(170,98,70),'concrete':(150,152,152),'rust':(166,88,48),'plastic':(224,70,60),'rubber':(64,62,68),'wax':(238,214,150),'soap':(200,226,232),'tar':(38,36,42),'oil':(52,48,40),'ash':(150,146,142),'charcoal':(58,54,54),'fire':(238,122,36),'flame':(246,150,44),'water':(62,112,212),
 'ocean':(36,84,160),'storm':(88,104,132),'cloud':(226,234,242),'moon':(206,212,224),'star':(250,232,140),'sun':(252,204,60),'galaxy':(72,46,130),'poison':(104,168,52),'toxic':(150,214,50),'acid':(178,226,64),'plasma':(200,86,226),'neon':(70,240,190),'demon':(124,24,30),'angel':(244,236,206),'zombie':(96,142,82),'creeper':(92,176,84),
 'spider':(62,50,54),'phoenix':(236,100,40),'fish':(132,164,186),'turtle':(92,140,78),'frog':(108,166,72),'shell':(232,204,186),'bee':(238,188,56),'witch':(92,54,124),'fairy':(244,180,226)}
HELD=('coral','topaz','moonstone','malachite','aquamarine','ivory','lava','pumpkin','seashell','cactus','watermelon','carrot','moss','snow','ghost','thunder')
WEAR=dict(helmet=('protects the head','an opening for the face and a nose guard'),chestplate=('protects the chest','wide shoulder plates and a narrow waist'),leggings=('protects the legs','a belt and knee plates'),boots=('protects the feet','a cuff and a thick sole'))
MAKE=dict(nugget=('a small lump used for crafting','a bright worn edge'),gear=('a machine part that turns','eight teeth and a hole in the middle'),plate=('a flat sheet used in machines','thin edges'),rod=('a straight bar used in machines and tools','flat ends'),dust=('fine powder used for crafting','loose grains'),ingot=('a bar used for crafting','a bright top face'))
HOLD=dict(pickaxe='mines stone and ore',sword='weapon for close fights',axe='chops wood',shovel='digs dirt and sand',hammer='smashes blocks',hoe='prepares soil for crops',spear='long weapon for stabbing',sickle='harvests crops')
W=.5   # of 1 for a usual picture: there are many of these, and they are all alike
def everything():
    """same rows as crafting.everything(). A name that already has a 16x16 picture from somewhere else (ender dust, Mekanism's netherite dust) is skipped: two drawings under one name blur it"""
    taken={r['name'].lower() for r in map(json.loads,open('data/dataset.jsonl')) if r['source']!='variants.py' and r['size']==16 and r['kind']=='item'}
    yield from (e for e in drawings() if e[0] not in taken)
def drawings():
    for m,c in NEW.items(): yield from shapes(m,c)
    g=np.random.default_rng(13)
    for m,c in THINGS.items():   # seven of the shapes each. No plates: a cheese plate is something else
        L=[e for e in shapes(m,c) if e[2]!='plate']; yield from (L[i] for i in sorted(g.permutation(len(L))[:7]))
def shapes(m,c):
    """all our shapes in one color"""
    assert m not in HELD
    for s,(pur,part) in WEAR.items(): yield f'{m} {s}',paint(T[s],c),s,'armor',pur,m,part,[f'{s} made of {m}',f'{m} armor, {s}'],W
    for s,(pur,part) in MAKE.items():
        n=f'{m} {s}'
        yield n,tool('ingot',c) if s=='ingot' else paint(speckle(MASK['dust'],n) if s=='dust' else T[s],c),s,'crafting ingredient',pur,m,part,[f'{s} made of {m}'],W
    for t in TOOLS: yield f'{m} {t}',tool(t,c),t,'tool' if t not in('sword','spear') else 'weapon',HOLD[t],m,'a wooden stick handle',[f'{t} made of {m}',*stick(t,f'{m} {t}')],W
if __name__=='__main__': main(everything,'synthetic9','variants.py')
