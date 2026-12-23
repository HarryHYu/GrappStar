"""Gets the real robot videos that tools/real_video.py uses: only the parts that are needed (1 to 3 GB of 11 to 17 GB each).

    python3 tools/fetch_real.py URL FOLDER FROM_S TO_S PICTURES_PER_S

The four recordings, all on zenodo.org, by Laura Gaspar, University of Coimbra, licence CC BY 4.0 (a wheeled robot; height and tilt of its camera were fitted to
its own depth pictures):
  outdoors, pavement and ramp  records/13874143/files/Outdoor_DEEC_withRamp.bag   0 149 6   height 0.71, pitch -6
  indoors 1                    records/13873937/files/ISRsea_Seq2.bag             0 103 6   height 0.707, pitch 14.9
  indoors 2 (never tuned on)   records/13873711/files/MRL_Seq2.bag                0 80 6    height 0.712, pitch 10.6
  indoors 3 (never tuned on)   records/13873937/files/ISRsea_Seq1.bag             0 80 6    height 0.712, pitch 14.2
"""
import collections
import concurrent.futures as cf
import json
import os
import struct
import sys
import threading
import urllib.request

import cv2
import numpy as np


def get(u,a,b):
    r=urllib.request.Request(u,headers={'Range':f'bytes={a}-{b}','User-Agent':'generic-research-client/1.0'})
    return urllib.request.urlopen(r,timeout=50).read()
def hdr(b):
    d={};i=0
    while i<len(b):
        n=struct.unpack_from('<I',b,i)[0];f=b[i+4:i+4+n];k,v=f.split(b'=',1);d[k.decode()]=v;i+=4+n
    return d
def recs(b):
    i=0
    while i+4<=len(b):
        n=struct.unpack_from('<I',b,i)[0]
        if i+4+n+4>len(b):return
        h=hdr(b[i+4:i+4+n]);m=struct.unpack_from('<I',b,i+4+n)[0]
        yield h,b[i+8+n:i+8+n+m];i+=8+n+m

u,out,t0,t1,fps=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]);os.makedirs(out,exist_ok=True)
b=get(u,0,8191);h,_=next(recs(b[13:]));p=struct.unpack('<Q',h['index_pos'])[0];t=get(u,p,p+80_000_000)
con={};ch=[]
for h,d in recs(t):
    if h['op']==b'\x07': con[struct.unpack('<I',h['conn'])[0]]=h['topic'].decode()
    if h['op']==b'\x06':
        q=lambda k:(lambda a:a[0]+a[1]*1e-9)(struct.unpack('<II',h[k]));ch.append((struct.unpack('<Q',h['chunk_pos'])[0],q('start_time'),{con.get(struct.unpack_from('<I',d,i)[0]) for i in range(0,len(d),8)}))
ch.sort();T0=min(c[1] for c in ch);end=[c[0] for c in ch[1:]]+[p]
want=[];last=-9;lastd=-9
C='/realsense/color/image_raw';D='/realsense/aligned_depth_to_color/image_raw'
for c,e in sorted(zip(ch,end),key=lambda z:z[0][1]):
    s=c[1]-T0
    if not t0<=s<=t1: continue
    a=False
    if C in c[2] and s-last>=1/fps-0.012: a=True;last=s
    if D in c[2] and s-lastd>=2: a=True;lastd=s
    if '/odom_wheels' in c[2] or '/tf_static' in c[2] : a=True
    if a: want.append((c[0],e))
print(len(want),'chunks',sum(e-a for a,e in want)/1e6,'MB',flush=True)
log=open(out+'/log.jsonl','a');lk=threading.Lock()
def st(d,i): n=struct.unpack_from('<I',d,i)[0];return d[i+4:i+4+n],i+4+n
def one(w):
    for k in range(4):
        try: b=get(u,w[0],w[1]-1);break
        except Exception as ex: err=ex
    else: print('lost',err);return
    h,d=next(recs(b))
    if h.get('compression')!=b'none': print('compressed',h.get('compression'));return
    for h,m in recs(d):
        if h['op']!=b'\x02': continue
        tp=con.get(struct.unpack('<I',h['conn'])[0]);a=struct.unpack('<II',h['time']);tt=round(a[0]+a[1]*1e-9-T0,4);r=None
        if tp in(C,D):
            i=12;_,i=st(m,i);H,W=struct.unpack_from('<II',m,i);enc,i=st(m,i+8);i+=1;step=struct.unpack_from('<I',m,i)[0];i+=8
            if tp==C:
                im=np.frombuffer(m,np.uint8,H*W*3,i).reshape(H,W,3);im=im[:,:,::-1] if enc==b'rgb8' else im
                cv2.imwrite(f'{out}/c_{tt:09.4f}.jpg',im,[1,92])
            else: cv2.imwrite(f'{out}/d_{tt:09.4f}.png',np.frombuffer(m,np.uint16,H*W,i).reshape(H,W))
        elif tp in('/cmd_vel','/odom_wheels','/realsense/imu','/mynteye/imu/data_raw','/realsense/color/camera_info'):
            if tp=='/cmd_vel': r=struct.unpack_from('<6d',m)
            else:
                i=12;f,i=st(m,i)
                if tp=='/odom_wheels': _,i=st(m,i);r=struct.unpack_from('<7d',m,i)+struct.unpack_from('<6d',m,i+56+288)
                elif 'imu' in tp: v=struct.unpack_from('<4d9d3d9d3d',m,i);r=v[13:16]+v[25:28]
                else:
                    H,W=struct.unpack_from('<II',m,i);_,i=st(m,i+8);n=struct.unpack_from('<I',m,i)[0];r=(W,H)+struct.unpack_from('<9d',m,i+4+8*n)
            with lk: log.write(json.dumps([tp,tt,r])+'\n')
with cf.ThreadPoolExecutor(5) as e: list(e.map(one,want))
log.close();print('done')
