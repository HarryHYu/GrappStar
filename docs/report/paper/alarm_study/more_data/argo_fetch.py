import json,sys,hashlib,urllib.request,os,re
r=json.load(open(sys.argv[1])); out=sys.argv[2]
for f in r['files']:
    k=f['key']
    if not re.fullmatch(r'exp\d+_(plano|cuesta|sensors)\.txt|README\.md',k): continue
    f_=os.path.join(out,k)
    if os.path.exists(f_) and 'md5:'+hashlib.md5(open(f_,'rb').read()).hexdigest()==f['checksum']: continue
    q=urllib.request.Request('https://zenodo.org/api/records/24167489/files/%s/content'%k,headers={'User-Agent':'generic-research-client/1.0'})
    b=urllib.request.urlopen(q,timeout=60).read()
    assert 'md5:'+hashlib.md5(b).hexdigest()==f['checksum'],k
    open(os.path.join(out,k),'wb').write(b)
print(len(os.listdir(out)))
