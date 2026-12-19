"""Inventory of a build's textures: size, format, MB, texels per metre (DDS width x the UV scale in materials.json)
and the materials using each, sorted by MB.

    python tools/texture_inventory.py build/lap/textures out/tex_inventory.tsv
"""
import json, os, struct, sys, collections
root = sys.argv[1]
out = sys.argv[2]
def dds(p):
    b = open(p,'rb').read(148)
    h, w = struct.unpack('<II', b[12:20]); mips = struct.unpack('<I', b[28:32])[0]
    fourcc = b[84:88]
    fmt = fourcc.decode('latin1').strip('\0')
    if fourcc == b'DX10':
        dx = struct.unpack('<I', b[128:132])[0]; fmt = 'DX10:%d' % dx
    elif fourcc == b'\0\0\0\0':
        bits = struct.unpack('<I', b[88:92])[0]; fmt = 'RGB%d' % bits
    return w, h, mips, fmt
m = json.load(open(os.path.join(root,'materials.json')))['materials']
users = collections.defaultdict(list); scale = {}
for name, d in m.items():
    for slot, f in (d.get('slots') or {}).items():
        users[f].append(name)
        uvk = {'sBase':'UV_A','sBase1':'UV_B','sSpec':'UV_C','sBump':'UV_D'}.get(slot,'UV_A')
        uv = (d.get('uv') or {}).get(uvk)
        if uv: scale.setdefault(f, set()).add(uv[0])
rows=[]
for f in sorted(os.listdir(root)):
    if not f.endswith('.dds'): continue
    p=os.path.join(root,f); w,h,mips,fmt=dds(p); mb=os.path.getsize(p)/2**20
    sc = sorted(scale.get(f,[]))
    tpm = ['%.0f'%(w*s) for s in sc]
    rows.append((f,w,h,mips,fmt,mb,','.join(tpm),' '.join(sorted(set(users.get(f,[])))[:6])+(' +%d'%(len(set(users.get(f,[])))-6) if len(set(users.get(f,[])))>6 else '')))
rows.sort(key=lambda r:-r[5])
with open(out,'w') as o:
    o.write('file\tw\th\tmips\tfmt\tMB\ttexels_per_m(u)\tmaterials\n')
    for r in rows: o.write('\t'.join(str(x) if not isinstance(x,float) else '%.2f'%x for x in r)+'\n')
print('total MB %.1f, files %d' % (sum(r[5] for r in rows), len(rows)))
g=collections.Counter()
for r in rows:
    pre = r[0].split('_')[0] if '_' in r[0] else r[0]
    g[pre]+=r[5]
for k,v in g.most_common(25): print('%-12s %7.1f'%(k,v))
