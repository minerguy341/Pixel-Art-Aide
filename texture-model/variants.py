"""Our own shapes in twenty more materials, so that an unusual material keeps our shape.   python variants.py
Round 13 learned thousands of new subjects, and a word our pictures never used ("coral boots") then pulled the picture over to the new ones. These are the drawings of
synth2.py and crafting.py in new colors, nothing else. The words in HELD are never drawn on any of these shapes: they test whether it works for a material the model has not seen."""
import json
from crafting import main,paint,speckle,T,MASK
from synth2 import tool,stick,TOOLS
NEW={'opal':(206,224,226),'citrine':(240,190,70),'jasper':(170,70,50),'agate':(190,122,92),'ice':(150,196,240),'slime':(112,190,92),'honey':(240,170,50),'magma':(220,100,34),'bamboo':(206,184,84),'candy':(240,130,170),
 'chocolate':(96,58,38),'prismarine':(100,176,156),'netherite':(72,62,66),'adamantine':(60,140,110),'orichalcum':(214,120,60),'shadow':(54,44,74),'blood':(140,20,28),'ebony':(48,42,46),'sculk':(16,74,86),'ender':(30,128,112)}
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
def shapes(m,c):
    """all our shapes in one color"""
    assert m not in HELD
    for s,(pur,part) in WEAR.items(): yield f'{m} {s}',paint(T[s],c),s,'armor',pur,m,part,[f'{s} made of {m}',f'{m} armor, {s}'],W
    for s,(pur,part) in MAKE.items():
        n=f'{m} {s}'
        yield n,tool('ingot',c) if s=='ingot' else paint(speckle(MASK['dust'],n) if s=='dust' else T[s],c),s,'crafting ingredient',pur,m,part,[f'{s} made of {m}'],W
    for t in TOOLS: yield f'{m} {t}',tool(t,c),t,'tool' if t not in('sword','spear') else 'weapon',HOLD[t],m,'a wooden stick handle',[f'{t} made of {m}',*stick(t,f'{m} {t}')],W
if __name__=='__main__': main(everything,'synthetic9','variants.py')
