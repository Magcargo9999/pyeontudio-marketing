import glob,json,re,base64,os
for f in glob.glob('/tmp/claude-tool-results/*/*'):
    try: t=json.load(open(f))[0]['text']
    except Exception: continue
    m=re.search(r'SHEET:([\w-]+):data:image/jpeg;base64,([A-Za-z0-9+/=]+)',t)
    if m:
        tag=m.group(1); d=tag[:2]; os.makedirs(d,exist_ok=True)
        p=f'{d}/hi_{tag}.jpg'
        if not os.path.exists(p): open(p,'wb').write(base64.b64decode(m.group(2))); print(p)
