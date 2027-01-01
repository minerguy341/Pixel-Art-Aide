"""Thousands of new subjects from Pixel Art Atlas (https://huggingface.co/datasets/Angais/pixel-art-atlas-1.4m, CC0, AI-made 16x16 sprites, 259 MB zip).
  python atlas.py UNPACKED_FOLDER        -> data/atlas/ (never committed: this script makes it again in about two minutes)
  python train.py --more data/atlas ...  -> practise on both, the sprites for the shapes and our own pictures for the look
What is done to them: interface icons are left out and people are rare; per subject only pictures whose outline is typical for it; words about the view or the drawing style are cut from the captions;
black outlines become a dark shade of the color next to them, which is how Minecraft draws them. Needs only what train.py needs."""
import collections,json,pathlib,re,sys
import numpy as np
KIND={'person':'pirate captain;knight;wizard;farmer;space marine;cavewoman;elf warrior;alien scientist;chef;ninja;goblin shaman;princess;nurse;soldier;monk;zombie pirate;explorer;witch;blacksmith;dwarf miner;viking',
 'icon':'heart icon;right arrow icon;empty checkbox;pause button;wifi symbol;mouse cursor;exclamation mark;health bar;settings icon;plus sign;speech bubble;road sign;zodiac symbol;recycling symbol',
 'building':'castle;lighthouse;cottage;barn;skyscraper;temple;watchtower;windmill;igloo;shop','vehicle':'pickup truck;fighter jet;sailboat;motorcycle;tank;race car;spaceship;train;helicopter;bulldozer',
 'effect':'explosion;lightning bolt;slash effect;smoke puff;fire burst;magic aura;shockwave','object':'teapot;vase;hammer;rope;lantern;backpack;guitar;telescope;key;book;candle;bucket;scissors;umbrella;clock;chair;flashlight;test tube rack;barrel;camera;sack of onions;coin;lock',
 'weapon':'sword;crossbow;dagger;spear;pistol;grenade;battle axe;staff;magic wand;bow','wearable':'helmet;leather boots;ring;wool scarf;chestplate;hat;necklace;gloves;cloak;jeans',
 'food':'bread;apple;sushi;cheese wheel;muffin;steak;soup bowl;ear of corn;slice of cake;potion bottle;glass of soda','plant':'sunflower;oak tree;mushroom;fern;pincushion cactus;rose;lotus root;berry bush',
 'animal':'wolf;jellyfish;frog;dragon;beetle;owl;shark;slime;spider;horse;ghost','material':'iron ingot;ruby gem;leather scrap;dragon scale;bone;feather;crystal shard;gear;copper wire;stone'}
MANY={'person':3,'icon':4,'building':8,'vehicle':6,'effect':6}; PER=14          # pictures per subject
SKIP=r'\b(icon|symbol|emote|cursor|checkbox|tetromino|chevron|question mark|exclamation|emoji|logo|flag|swastika)\b'
VIEW=r'\b(front|side|back|rear|top|three-quarter|isometric)[- ]view\b|\b(top-down|isometric)\b|\s(in|with) (\w+[- ]){0,2}(colou?rs|contrast|shading|palette|tones|outlines?)$'
OURS=r'\b(iron|gold|golden|copper|steel|silver|bronze|wooden|oak|birch|spruce|stone|clay|leather|diamond|emerald|ruby|sapphire|amethyst|bone|glass|wool|crystal|obsidian|brass)\b'
HELD=r'\b(saxophone|typewriter|pineapple|penguin|snail|roller skate|watering can|accordion|pretzel)s?\b'   # never practised, under any name: to test subjects the model has not seen
LEFT=r'\banchors?\b'   # left out of round 13 too, but no test word: our own set has Mekanism's anchor upgrade
OURS_ALREADY=r"^(((armored|plate|adventurer|hunter|ranger|combat|chainmail|leather) )?(boots|leggings|chestplate|cuirass)|greaves|helmet|((arming|short|knight|hero's|training) )?sword|pickaxe|((hand) )?axe|shovel|sickle|hammer|(short )?spear|(small )?ingot|(gold|silver) nugget|gear cog|plate)$"   # things we draw ourselves, in one fixed shape: a second shape under the same name only blurs it
def unseen(rows):
    """stops when a test word is in our own set as well, or the test would not be about something new"""
    bad=[r['name'] for r in rows if re.search(HELD,' '.join([r['name'],*r['captions']]),re.I)]
    if bad: raise SystemExit(f'held-out words are practised in data/dataset.jsonl: {bad[:5]}')
def kinds(subjects):
    """nearest examples in our own text model. Rough, which is fine: it only decides how many pictures a subject gets"""
    import torch; from data import Text; enc=Text('cpu'); K=list(KIND)
    def emb(L):
        o=[]
        for i in range(0,len(L),128): h,m=enc(L[i:i+128]); o.append(h[torch.arange(len(h)),m.sum(1)-1])
        return torch.cat(o)
    y=emb([x for k in K for x in KIND[k].split(';')]); of=np.array([i for i,k in enumerate(K) for _ in KIND[k].split(';')]); z=emb(subjects); n=lambda a:torch.nn.functional.normalize(a-z.mean(0),dim=1)
    s=(n(z)@n(y).T).numpy(); return dict(zip(subjects,(K[i] for i in np.stack([np.sort(s[:,of==i],1)[:,-3:].mean(1) for i in range(len(K))],1).argmax(1))))
def soft(a,keep=.34):
    """a: N,16,16,4 uint8. Near-black pixels at the rim of the drawing take a dark shade of the colors next to them; black things stay black"""
    c=a[...,:3].astype(np.float32); m=a[...,3]>127; lum=c@np.array([.299,.587,.114],np.float32); p=np.pad(m,((0,0),(1,1),(1,1)))
    rim=m&~(p[:,:-2,1:-1]&p[:,2:,1:-1]&p[:,1:-1,:-2]&p[:,1:-1,2:]); dark=rim&(lum<46); src=m&~dark; o=c.copy(); todo=dark.copy()
    for r in(1,2):
        s=np.zeros_like(c); n=np.zeros(m.shape,np.float32); C=np.pad(c*src[...,None],((0,0),(r,r),(r,r),(0,0))); M=np.pad(src.astype(np.float32),((0,0),(r,r),(r,r)))
        for y in range(2*r+1):
            for x in range(2*r+1): s+=C[:,y:y+16,x:x+16]; n+=M[:,y:y+16,x:x+16]
        k=todo&(n>0); o[k]=s[k]/n[k][:,None]*keep; todo&=~k
    b=a.copy(); b[...,:3]=np.where(dark[...,None],np.maximum(o,c*.6),c).clip(0,255).round(); b[~m]=0; return b
def clean(c): return re.sub(r'\s+',' ',re.sub(VIEW,'',c)).strip(' ,')
def main(src,out='data/atlas',seed=0):
    unseen(map(json.loads,open('data/dataset.jsonl'))); src=pathlib.Path(src); out=pathlib.Path(out); out.mkdir(parents=True,exist_ok=True); L=lambda f:np.load(src/f,mmap_mode='r',allow_pickle=False)
    T=L('tokens.npy'); P=L('palette.npy'); sp=np.asarray(L('split.npy')); C=json.load(open(src/'captions.json')); O=json.load(open(src/'objects.json')); g=np.random.default_rng(seed); by=collections.defaultdict(list)
    for i,o in enumerate(O):
        if sp[i]==0: by[o].append(i)
    K=kinds(sorted(by)); pick=[]
    for o in sorted(by):
        if re.search(SKIP,o): continue
        v=np.array(by[o]); m=np.asarray(T[v[0]:v[-1]+1] if v[-1]-v[0]==len(v)-1 else T[v])!=0; t=m.mean(0)>.5; iou=(m&t).sum(1)/np.maximum(1,(m|t).sum(1)); full=m.mean(1)
        ok=(iou>=np.quantile(iou,.3))&(full>.12)&(full<.93); q=[(i,clean(C[i])) for i in v[ok]]; q=[(i,c) for i,c in q if 0<len(c.split())<=11]; g.shuffle(q); n=MANY.get(K[o],PER); seen=set(); got=[]
        def take(f,k):
            for i,c in q:
                if k<=0: break
                if int(i) not in seen and f(c): seen.add(int(i)); got.append((int(i),c,o)); k-=1
        take(lambda c:len(c.split())<=len(o.split())+1,max(1,n//4)); take(lambda c:re.search(OURS,c) and len(c.split())<=8,n//3); take(lambda c:True,n-len(got)); pick+=got
    from things import words; drawn=words()
    pick=[x for x in pick if not re.search(f'{HELD}|{LEFT}',f'{x[1]} {x[2]}',re.I) and not re.match(OURS_ALREADY,x[2]) and x[2].lower() not in drawn]; i=np.array([x[0] for x in pick]); t=np.asarray(T)[i].reshape(-1,16,16); a=soft(np.concatenate([P[t],(t!=0)[...,None]*255],-1).astype(np.uint8))
    from mcstyle import fit
    with open(out/'dataset.jsonl','w') as f:
        for n,(j,c,o) in enumerate(pick): f.write(json.dumps(dict(pixels=n,size=16,kind='item',tile=False,group=0,weight=1.,fit=fit(a[n],'item',c),name=o,category=K[o],purpose='',materials=[],recipe=None,parts=[],colors=[],captions=[c]*2+[o],plain=True,synthetic=True,source_row=j))+'\n')
    np.savez_compressed(out/'pixels.npz',px=a); print(len(pick),'pictures of',len({x[2] for x in pick}),'subjects',dict(collections.Counter(K[x[2]] for x in pick)))
if __name__=='__main__':
    if len(sys.argv)<2: raise SystemExit(__doc__)
    main(sys.argv[1])
