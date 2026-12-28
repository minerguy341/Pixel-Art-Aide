"""Turn extracted facts into structured descriptions + training captions. usage: caption.py KEPT.pkl"""
import pickle,sys,re,json,pathlib,collections
import numpy as np
from PIL import Image
# seen by eye: flattened 3D-model sheets or half-layers that slipped past filter.py
DROP=re.compile(r'item/(.*/)?(free_runners|jetpack|leds|scuba_tank|scuba_glass|chemical_sprayer\w*|cestus|studded_cestus|turret_operator\w*|camera|camera_gold|flash|lens|viewfinder|umbrella_held|rolling_pin_\w+|vanilla_sword|\w+_contents|meat_spaghetti|sauce_spaghetti|eucalyptus_log|prismoss_side)$|spartan.*item/(.*/)?(battleaxe|club|dagger|flanged_mace|katana|longsword|rapier|saber)$')
COL={'black':(22,22,26),'dark gray':(66,66,70),'gray':(125,125,128),'light gray':(180,180,184),'white':(238,238,238),'red':(190,35,35),'dark red':(100,20,25),'orange':(225,120,30),'yellow':(240,205,55),'gold':(215,160,40),'brown':(120,78,42),'dark brown':(66,42,24),'tan':(200,165,110),'cream':(240,222,175),'green':(70,145,45),'dark green':(35,75,35),'lime':(140,215,60),'teal':(30,125,120),'cyan':(75,215,215),'light blue':(130,185,235),'blue':(45,80,190),'dark blue':(25,35,90),'purple':(120,50,165),'dark purple':(55,28,80),'magenta':(205,60,185),'pink':(240,150,180)}
CN=list(COL);CV=np.array(list(COL.values()),float)
def colors(px):
    o=px[px[...,3]>40][:,:3].astype(float); d=((o[:,None]-CV[None])**2*[.3,.5,.2]).sum(-1).argmin(1); c=collections.Counter(CN[i] for i in d)
    return [k for k,v in c.most_common(3) if v/len(o)>.13]
WOOD=np.array([(75,51,16),(100,67,20),(54,36,10),(90,60,22),(66,46,13),(43,29,8)],float)
def woodbase(px):
    """is the bottom of the sprite a dark wooden bowl/plate?"""
    m=px[...,3]>40; rows=np.where(m.any(1))[0][-3:]; p=np.concatenate([px[y][m[y]][:,:3] for y in rows]).astype(float)
    return float((np.sqrt(((p[:,None]-WOOD[None])**2).sum(-1)).min(1)<34).mean())
def glass(px):
    o=px[px[...,3]>40][:,:3].astype(int); return int(((o[:,2]>o[:,0]+25)&(o[:,2]>150)&(o[:,2]>=o[:,1])).sum())
def human(i):
    s=i.lstrip('#~').split(':')[-1].split('/')
    if len(s)>1 and s[-2] in('ingots','nuggets','dusts','gems','rods','plates','seeds'): return s[-1].replace('_',' ')+' '+{'ingots':'ingot','nuggets':'nugget','dusts':'dust','gems':'gem','rods':'rod','plates':'plate','seeds':'seeds'}[s[-2]]
    return s[-1].replace('_',' ')
RANK=['crafting_shaped','crafting_shapeless','smithing','smithing_transform','cooking','smelting','stonecutting','cutting']
VERB={'cooking':'cooked in a pot from','smelting':'smelted from','smoking':'smoked from','campfire_cooking':'grilled from','cutting':'cut from','stonecutting':'cut from','milling':'milled from','crushing':'crushed from'}
def recipe(r):
    me=r['item'].split(':')[-1]
    q=[x for x in r['recipes'] if x['ing'] and r['item'] not in x['ing'] and not any(re.search(re.escape(me)+r's?_(crate|bag|block|sack|bale)|_block$|storage_blocks',i) for i in x['ing'])]
    if not q: return None,[]
    x=min(q,key=lambda x:RANK.index(x['type']) if x['type'] in RANK else 50); n=list(dict.fromkeys(human(i) for i in x['ing']))
    return VERB.get(x['type'],'crafted from' if 'craft' in x['type'] or 'smithing' in x['type'] else 'made from'),n[:6]
# (pattern on name, category, purpose)
P=[(r'spawn egg','spawn egg','spawns a creature when used'),
(r'\bseeds?\b.*|pips?$','seeds','planted to grow a new plant'),
(r'knife','knife','short blade for cutting food and harvesting'),(r'battleaxe','battleaxe','heavy two-sided axe for combat'),(r'(great|long|short)?sword|katana|saber|rapier|scimitar','sword','bladed melee weapon'),
(r'parrying dagger','dagger','off-hand dagger for blocking attacks'),(r'dagger|shuriken','small blade','light, fast weapon for stabbing or throwing'),(r'tomahawk|boomerang|javelin','throwing weapon','thrown at enemies from a distance'),
(r'battle hammer|warhammer|mace|club|maul','blunt weapon','heavy melee weapon for smashing'),(r'halberd|glaive|lance|spear|pike|quarterstaff|scythe','polearm','long-reach melee weapon'),
(r'pickaxe|drill|mattock','mining tool','breaks stone and ores'),(r'\baxe','axe','chops wood'),(r'shovel','shovel','digs soil and sand'),(r'\bhoe\b','hoe','tills soil for farming'),
(r'quiver','quiver','stores and carries ammunition'),(r'arrow|bolt\b','ammunition','fired from a bow or crossbow'),(r'crossbow|bow\b(?!l)','ranged weapon','fires arrows or bolts'),(r'shield','shield','held up to block attacks'),
(r'wrench|configurator|hammer|cutters?|crowbar|wand|staff|scepter','tool','hand tool for building or adjusting things'),
(r'backpack|pouch|money bag','bag','carries items'),(r'lighter|brazier|torch|lantern|candle|lamp|sconce','light source','makes flame or light'),
(r'helmet|chestplate|leggings|boots|hat|shoes|slippers|socks|gloves?|gauntlet|gown|pants|scarf|goggles|snorkel|flippers|bodyarmor|claws|snowshoes|bunny hoppers|aqua dashers','wearable','worn for protection or a special ability'),
(r'necklace|pendant|charm|ring$|totem|monocle|watch','trinket','magical accessory worn or carried for an effect'),
(r'unit$','upgrade module','plugged into powered armor or tools to add an ability'),(r'upgrade','upgrade','added to a machine to improve it'),
(r'circuit|control|chip$|drive|core','electronic component','part for building machines'),
(r'ingot','ingot','refined metal used for crafting'),(r'nugget','nugget','small piece of metal used for crafting'),(r'dust|sawdust|sulfur|^salt$','powder','ground material used for crafting or processing'),
(r'clump|shard|crystal\b|raw |enriched|pellet|gem|cluster','raw material','ore or mineral used for processing and crafting'),
(r'\bcast$|mold','casting mold','shapes molten metal into a part; the hole is the part outline'),
(r'coin','coin','money for trading'),(r'photograph|album|camera|film|chromatic|sensitivity|black and white','photography item','used to take, store or show photos'),
(r'music disc','music disc','plays music in a jukebox'),(r'manual|book|encyclopedia|atlas|dictionary','book','read for information'),
(r'waystone|wormhole|void|scroll','teleport item','used for travelling between places'),
(r'juice|tea\b|latte|milkshake|cider|cocoa|wine|bubble tea|smoothie|nectar|antidote|recall potion|milk\b','drink','drunk to restore hunger or give an effect'),
(r'jam|jelly|caviar|roe$|jar$|butter bottle|oil bottle','preserve','jarred food ingredient or spread'),
(r'(apple|berry|berries|pie|cake|cookie|sandwich|burger|soup|stew|salad|rice|pasta|spaghetti|noodle|bacon|steak|beef|chicken|mutton|cod|salmon|pork|sausage|egg|cheese|bread|toast|dough|potato|tomato|onion|cabbage|garlic|ginger|popsicle|skewer|wrap|kebab|roll|dumpling|omelette|ham\b|curry|muffin|baklava|gumm|marshmallow|smore|flan|lumpia|polvorone|pandesal|ensaymada|hopia|tocino|sisig|silog|inasal|ube|halo|feast|peanut|lemon|cranberr|asparagus|chili|fruit|melon|ratatouille|jerky|meat|leg\b|goat|venison|shulker|pie|patty|popper|rangoon|candy|cantaloupe|cactus flesh|pudding|custard|kelp roll|shepherds|bbq|barbecue|barbeque|food|acorn|blini|cinnamon|sweet|dessert|biscuit|gravy|sinigang|stuffed|fries|taco|cuts?$|slice)','food','eaten to restore hunger or used in cooking'),
(r'trapdoor','trapdoor','hinged hatch that opens and closes'),(r'door','door','opens and closes an entrance'),(r'sign','sign','shows written text'),(r'fence|gate|railing|wall$|hedge','barrier','blocks movement around an area'),
(r'\bore\b','ore block','mined for its mineral; specks of mineral sit in a host rock'),(r'planks','planks','wooden building block'),(r'\blogs?\b|\bwood\b|bark|stem','log','tree trunk block'),(r'leaves|leaf litter','leaves','tree foliage'),
(r'sapling|flower|shrub|bush|fern|grass(?! block)|vines?|mushroom|clover|cattail|lily|sage|coneflower|crop|stage|roots?|plant|cactus|moss|reed|orchid|tulip|daisy|lupine|hyssop|branch|petal','plant','natural decoration or crop'),
(r'path|paving|flagstone|cobble|herringbone','paving','ground surface for paths and floors'),(r'bricks?|tiles?|concrete|stone|chalk|marble|granite|basalt|glass|dirt|mud|sand|gravel|peat|silt|terracotta','building block','building or terrain block'),
(r'cabinet|counter|drawer|desk|table|chair|sofa|couch|sink|bathtub|chimney|bed|cushion|shelf|bookstack|frame|curtain|blinds?|picture|pot|stove|bench|crate|bag|barrel|basket|chest|rope|canopy|mat','furniture or decoration','furnishes and decorates a room or stores things'),
(r'factory|machine|tank|cable|pipe|generator|engine|reactor|turbine|smelter|foundry|casing|motor|pump|canister|cell|coil|solar|extractor|distillation|turret|purification|crusher|energ|port|valve|chute|charger|infuser|bin|boiler|induction|chamber|structure|compressor|sawmill|teleporter|laser|assembl|detector|scanner|reader|tablet|geiger|dosimeter|telepo|electro','machine or machine part','processes, stores or moves items, fluids or energy')]
PB=[(r'leaves|leaf litter','leaves','tree foliage'),(r'planks|\bboard\b','planks','wooden building block'),(r'crate|sack|\bbag\b|\bbarrel|basket','storage block','a container packed with goods, used to store or decorate'),
(r'path|paving|flagstone|cobblestone|herringbone','paving','ground surface for paths and floors'),
(r'sink|bathtub|counter|drawer|cabinet|desk|chimney|table|stump|sofa|chair','furniture or decoration','furnishes and decorates a room or stores things'),
(r'flowing fluid|still fluid','fluid','flowing or resting liquid surface'),(r'pie\b|cake|feast|roast|stew|salad','placed food','a dish placed in the world and eaten in portions')]
P=[(re.compile(a,re.I),b,c) for a,b,c in P];PB=[(re.compile(a,re.I),b,c) for a,b,c in PB]
FACE={'top':'top face','bottom':'bottom face','side':'side face','front':'front face','back':'back face','end':'end face','inside':'inside face','upper':'upper half','lower':'lower half','middle':'middle section','left':'left side','right':'right side'}
STATE={'active':'switched on','on':'switched on','lit':'lit','ignited':'with a burning flame','open':'open','broken':'broken'}
def parts(r,name,cat,ing,ingt):
    out=[];T=' '.join(ing); has=lambda *w:any(x in T for x in w); rec=bool(ing)
    def add(p,inrec,why): out.append(dict(part=p,in_recipe=(inrec if rec else None),why=why))
    if cat=='seeds': add('loose scattered seeds with no bag' if not re.search('acorn|seed$',name) else 'a single large seed or cone',None,'seeds are drawn enlarged so they can be recognised')
    elif cat in('knife','sword','battleaxe','dagger','small blade','throwing weapon','blunt weapon','polearm','axe','shovel','hoe','mining tool') and r['size']<=32 and 'cryomarble' not in name: add('a handle',has('stick','handle','pole','rod','wood','plank'),'the handle is what the player grips')
    elif cat=='quiver': add('feathered arrows or bolts sticking out',False,'they show how full the quiver is') if re.search(r'\d$',r['rel']) else None; add('metal end cap',None,'the cap colour marks the quiver size')
    elif cat=='drink' or cat=='preserve':
        if glass(r['px'])>=10 or re.search(r'\bjar\b|bottle',name): add('glass jar' if re.search('jar|jam|jelly|roe|caviar',name) else 'glass bottle or mug',has('bottle','jar','glass'),'a liquid or spread needs a container; only the filling colour changes between flavours')
    elif cat=='food':
        if re.search('popsicle|skewer|stick|candy|marshmallow',name): add('wooden stick',has('stick'),'the stick is held while eating')
        elif re.search(r'\bcup\b',name): add('clay mug',has('cup','mug','brick'),'soup is carried in a mug; the mug is the same for every soup')
        elif 'leaf feast' in name: add('green leaf underneath',has('leaf'),'the leaf is the serving plate')
        elif woodbase(r['px'])>=.6 and (has('bowl') or (ingt or '').startswith('cooked') or re.search(r'stew|soup|salad|rice|pasta|with|noodle|pie\b|platter|silog|and ',name)) and not re.search(r'burger|sandwich|toast|slice|cookie|jerky|roast(ed)? acorn|bread|wrap|pie$|muffin',name): add('dark wooden bowl or plate',has('bowl','plate'),'cooked meals are served in a wooden bowl that is returned after eating')
    elif cat=='ore block': add('plain host rock around the mineral',None,'ore generates inside natural stone; only the specks change between ores')
    elif cat=='upgrade module': add('gray circuit board with gold contacts',None,'every module shares this board; only the green screen symbol changes')
    elif cat=='casting mold': add('plate around a cut-out',None,'the plate is the same for every cast; the cut-out shows which part it makes')
    elif cat=='sign' and 'hanging' in name: add('chains or ropes',has('chain','rope'),'they hold the sign up')
    elif cat=='bag': add('drawstring or straps',has('string','leather','strap'),'shows it is a carried container, not its contents')
    elif cat=='trinket' and re.search('necklace|pendant|charm',name): add('cord or chain',has('string','chain'),'it is worn around the neck')
    return [p for p in out if p]
def art(s): return ('an ' if s[0] in 'aeiou' else 'a ')+s
def describe(r):
    base=r['rel'].split('/')[-1]; w=[{'flow':'flowing fluid','still':'still fluid'}.get(x,x) for x in re.split('[_-]',base.lower()) if x not in('texture','shared','new','old')] or [base]; name=' '.join(w); face=state=None
    if r['kind']=='block':
        for x in list(w):
            if x in FACE and len(w)>1 and not face: face=FACE[x]; w.remove(x)
    for x in list(w):
        if x in STATE and len(w)>1: state=STATE[x]; w.remove(x)
    st=[x for x in w if re.fullmatch(r'stage\d+|\d+',x)]; w=[x for x in w if not re.fullmatch(r'stage\d+|\d+|gui|mm|item|block|held',x)] or w
    name=' '.join(w); folder=r['rel'].split('/')[1:-1]
    fold=' '.join(folder).replace('_',' ')
    if len(w)<=2 and folder and not set(re.split(r'\W+',fold))&set(w): name=(name+' '+re.sub(r's$','',folder[-1].replace('_',' '))).strip()
    if r['title'] and r['kind']=='item' and not state and not st and len(r['title'])<45 and not re.search(r'[%§]',r['title']): name=r['title'].lower()
    if re.search('dust_',base) and 'dirty' not in base: name=name if 'dust' in name else name+' dust'
    cat=pur=None
    for pat,c,p in (PB if r['kind']=='block' else [])+P:
        if pat.search(name): cat,pur=c,p;break
    else:
        for pat,c,p in P:
            if pat.search(fold+' '+' '.join(t for t in r['tags'] if 'mineable' not in t and 'needs_' not in t and 'enchantable' not in t)): cat,pur=c,p;break
    if cat=='seeds' and r['kind']=='block': cat,pur='plant','natural decoration or crop'
    verb,ing=recipe(r) if r['kind']=='item' else (None,[])
    pt=parts(r,name,cat,ing,verb); cl=colors(r['px'])
    mats=[m for m in re.findall(r'\b(iron|gold(?:en)?|copper|bronze|steel|silver|lead|tin|aluminum|brass|netherite|diamond|emerald|obsidian|stone|wooden|oak|spruce|birch|jungle|acacia|dark oak|mangrove|cherry|bamboo|crimson|warped|pale oak|glass|leather|bone|quartz|amethyst|osmium|uranium|platinum|nickel|invar|electrum|constantan|deepslate|blackstone|andesite|diorite|granite|sandstone|flint|concrete|redwood|maple|willow|palm|pine|cypress|wisteria|baobab|eucalyptus|magnolia|larch|kapok|socotra)\b',name)]
    mats=list(dict.fromkeys(mats)); full=name+(f', {face}' if face else '')+(f', {state}' if state else '')+(f', growth stage {st[0][5:]}' if st and st[0].startswith('stage') else '')
    kind='seamless block' if r['tile'] else r['kind']
    d=dict(name=full,category=cat,purpose=pur,materials=mats,recipe=(verb+' '+', '.join(ing)) if ing else None,parts=pt,colors=cl,lore=[re.sub(r'[_§]','',x) for x in r['desc'][:1] if len(x)<110])
    C=[full,f"minecraft {kind} texture, {full}",f"{full}, {' and '.join(cl)}"+(f", {cat}" if cat and cat not in full else '')]
    if pur: C.append(f"{full}, {cat}, {pur}")
    if ing: C.append(f"{full}, {verb} {', '.join(ing[:5])}")
    for p in pt: C.append(f"{full}, shown with {p['part']}"+(' that is not part of the recipe' if p['in_recipe'] is False else '')+f", because {p['why']}")
    d['captions']=list(dict.fromkeys(C)); return d
if __name__=='__main__':
    K=[r for r in pickle.load(open(sys.argv[1],'rb')) if not DROP.search(r['mod']+'/'+r['rel'])]
    lic={m['slug']:m for m in json.load(open('data/mods.json'))}; root=pathlib.Path('data/images'); rows=[]; cnt=collections.Counter(r['group'] for r in K)
    for r in K:
        f=root/r['mod']/(r['rel'].replace('/','__')+'.png'); f.parent.mkdir(parents=True,exist_ok=True); Image.fromarray(r['px']).save(f)
        m=lic[r['mod']]; rows.append(dict(file=str(f.relative_to('data')),size=r['size'],kind=r['kind'],tile=r['tile'],group=r['group'],weight=round(cnt[r['group']]**-.5,3),**describe(r),mod=m['title'],authors=m['authors'],license=m['license'],source=m['page'],original_path=r['path'],vanilla_similarity=round(r['sim'],3)))
    open('data/dataset.jsonl','w').write('\n'.join(map(json.dumps,rows)))
    print(len(rows),'no category',sum(not x['category'] for x in rows)); print(collections.Counter(x['category'] for x in rows).most_common(60)); print('uncategorised',[x['name'] for x in rows if not x['category']][::7][:60])
    import random; random.seed(4)
    for x in random.sample(rows,14): print(x['file'],'|',x['captions'][2:])
    for w in('steak_and_potatoes','diced_potatoes','apple_cider','hamburger.','cabbage_seeds','venison_stew_cup','roe_jar','ratatouille','iron_ingot','onion.','fried_egg'):
        for x in [x for x in rows if '__'+w in x['file']][:1]: print('*',x['name'],x['recipe'],x['parts'])
