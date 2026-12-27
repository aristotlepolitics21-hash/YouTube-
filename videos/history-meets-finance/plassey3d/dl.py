import json,urllib.request as u,os,concurrent.futures as cf
H={'User-Agent':'asset-fetch'}
def g(url): return u.urlopen(u.Request(url,headers=H),timeout=90).read()
def model(n,res='1k'):
    j=json.loads(g(f'https://api.polyhaven.com/files/{n}')); b=j['blend'][res]['blend']
    d=f'assets/{n}'; os.makedirs(d,exist_ok=True)
    out=[(b['url'],f'{d}/{n}.blend')]+[(v['url'],f'{d}/{k}') for k,v in b.get('include',{}).items()]
    for url,p in out:
        os.makedirs(os.path.dirname(p),exist_ok=True)
        if not os.path.exists(p): open(p,'wb').write(g(url))
    return n,round(sum(os.path.getsize(p) for _,p in out)/1e6,1)
def hdri(n):
    j=json.loads(g(f'https://api.polyhaven.com/files/{n}')); p=f'assets/{n}.hdr'
    open(p,'wb').write(g(j['hdri']['2k']['hdr']['url'])); return n
with cf.ThreadPoolExecutor(8) as ex:
    fs=[ex.submit(model,n) for n in ['cannon_01','island_tree_01','island_tree_02','jacaranda_tree','horse_statue_01','grass_medium_01','grass_medium_02','brown_mud_03','grass_path_3','muddy_tracks','wooden_barrels_01','Barrel_01']]
    fs+=[ex.submit(hdri,n) for n in ['belfast_open_field','farmland_overcast']]
    for f in fs:
        try: print(f.result())
        except Exception as e: print('ERR',repr(e)[:150])
