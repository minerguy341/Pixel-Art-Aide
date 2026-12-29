"""What each material is and how it looks, so the model learns "wood" or "polished metal" and not only names like "pine" or "invar".
Adds descriptions while the training data loads; data/dataset.jsonl is not changed. python materials.py  shows coverage."""
import re
# family: (words that mean it, how it looks). First match wins, so special cases come first.
FAMILY={
 'plant':(r'leaves|leaf|sapling|flower|grass|moss block|vine|roots?|fern|bush|crop|hay|petals?|mushroom|cactus|kelp|lichen',['organic','leafy','irregular clumps','matte']),
 'glass':(r'glass|window|pane',['transparent','smooth','shiny','thin highlights']),
 'cloth':(r'wool|carpet|cloth|fabric|silk|cotton|canvas|linen|felt|curtain|rug|quilt|thatch',['soft','woven','fibrous','matte']),
 'leather':(r'leather|hide|pelt|fur',['soft','slightly wrinkled','stitched','dull sheen']),
 'ceramic':(r'terracotta|glazed|porcelain|ceramic|clay|concrete|cement|plaster|stucco',['smooth','fired clay','even surface','matte']),
 'ice':(r'ice|frost|snow',['cold','pale','smooth','slightly see-through']),
 'crystal':(r'amethyst|quartz|diamond|emerald|ruby|sapphire|jade|topaz|crystal\w*|gem\w*|moonstone|prismarine|garnet|opal|peridot|fluorite|certus|lapis|citrine|onyx',['hard','faceted','shiny','bright sharp highlights']),
 'bone':(r'bone|ivory|skull|horn|shell',['hard','pale','porous','matte']),
 'earth':(r'dirt|mud|soil|sand(?!stone)|gravel|silt|peat|loam|ash|farmland|podzol',['loose','grainy','soft','matte']),
 'stone':(r'\w*stone|slate|deepslate|granite|marble|basalt|cobble|andesite|diorite|obsidian|tuff|calcite|nether(?:rack| bricks)?|rock|dolomite|shale|gneiss|gabbro|schist|travertine|chalk|scoria|serpentine|dacite|rhyolite|asphalt|bricks?|tiles?|paving|flagstone',['hard','rough','mineral','matte']),
 'wood':(r'wood\w*|planks?|logs?|bark|timber|oak|birch|spruce|acacia|cherry|mangrove|jungle|bamboo|crimson|warped|maple|redwood|magnolia|wisteria|pine|larch|kapok|palm|baobab|socotra|willow|mahogany|ebony|fir|cedar|cypress|aspen|ashen|walnut|teak|chestnut|dead|hellbark|jacaranda|umbran|rubber|skyris|zelkova|eucalyptus|joshua|brimwood|blackwood|stripped',['warm','grain lines','fibrous','matte']),
 'metal':(r'iron|gold(?:en)?|copper|steel|bronze|brass|tin|silver|cobalt|zinc|lead|nickel|metal\w*|netherite|osmium|constantan|electrum|invar|alumin(?:i)?um|platinum|titanium|uranium|tungsten|manyullyn|hepatizon|rose gold|pewter|chrom\w*|girder|gear|andesite alloy|casing',['hard','smooth','shiny','clean bright edges'])}
RX={k:re.compile(rf'\b(?:{w})\b') for k,(w,_) in FAMILY.items()}
SKIP={'food','drink','preserve','seeds','fluid','powder'}  # "cherry pie" is not wood
FINISH=[(r'polished|smooth|cut',['polished','smooth']),(r'cobble\w*|rough|raw',['rough','uneven']),(r'mossy|overgrown',['with green moss','damp']),(r'cracked|broken|damaged',['cracked','old']),(r'rust\w*|oxidized|weathered|exposed',['weathered','worn']),(r'chiseled|carved',['carved','decorated']),(r'bricks',['laid as bricks']),(r'planks',['sawn into boards']),(r'glowing',['glowing'])]
def family(r):
    """main material family of a texture, or None if its name does not tell"""
    n=r['name'].lower()
    if r['category'] in SKIP: return None
    if r['category'] in('plant','leaves'): return 'plant'
    if re.search(r'\bores?\b',n): return 'stone'
    for k in('plant','glass','cloth'):
        if RX[k].search(n): return k
    for t in(' '.join(r['materials']).lower(),n):  # 'iron bricks' are made of iron
        for k,x in RX.items():
            if x.search(t): return k
    return None
def describe(r):
    """[(caption)] that name the family and its look; half leave out the texture's own name, so looks are tied to the family and not to one block"""
    k=family(r)
    if not k: return []
    n=r['name'].lower(); look=FAMILY[k][1]; fin=[w for x,W in FINISH if re.search(rf'\b(?:{x})\b',n) for w in W]
    if any(w in('polished','smooth') for w in fin): look=[w for w in look if w!='rough']
    if any(w in('rough','uneven') for w in fin): look=[w for w in look if w not in('smooth','shiny')]
    c=r['category']; t=c if c and c not in('building block','storage block','raw material') else 'block' if r['tile'] else 'item'; t='' if t=='planks' and k=='wood' else t; col=(r['colors'] or [''])[0]; j=lambda *a:' '.join(x for x in a if x)
    if re.search(r'\bores?\b',n): return [f'{n}, metal or gem spots in stone',f'stone {t} with ore spots, rough']
    f=', '.join(fin+[w for w in look if w not in fin])
    return [f'{n}, made of {k}, {f}',f'{n}, {k}',j(col,k,t)+f', {f}',j(col,k,t),j(fin[0] if fin and ' ' not in fin[0] else '',k,t)+f', {look[0]} and {look[-1]}']
if __name__=='__main__':
    import json,collections
    R=[r for r in map(json.loads,open('data/dataset.jsonl',encoding='utf-8')) if r['size']==16]; F=[family(r) for r in R]
    print(collections.Counter(F).most_common()); print('blocks',collections.Counter(f for f,r in zip(F,R) if r['tile']).most_common())
    print('unmatched blocks:',[r['name'] for f,r in zip(F,R) if not f and r['tile'] and r['category'] not in SKIP][:120])
    import random; random.seed(1)
    for k in FAMILY: print(k,'<-',random.sample([r['name'] for f,r in zip(F,R) if f==k],min(9,F.count(k))))
    for n in('mossy basalt cobble','stripped pine log','polished iron','red wool','mossy slate'): print(next((describe(r) for r in R if r['name']==n),n+' missing'))
