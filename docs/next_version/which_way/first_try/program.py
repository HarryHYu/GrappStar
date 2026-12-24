"""Independent rebuild from README.md + places.txt only. Choices fixed BEFORE the first run.
 place : free-wheel share lognormal, middle .55, range .27-1.1 = 10-90 %; driven factor uniform .3-1;
         104 g scoop 30 N x lognormal 20 %, nothing in 15 of 100; screw hold from places.txt
         (settled soil, LONG point, set by hand pressed 0.3 x rover weight, at most 1.5 kg), range = 10-90 %, cap 49 N.
 test  : every pull has 30 % lognormal scatter; median of three pulls is scored.
 doors : 1 wheels (driven): need <= 0.7 x 2 kg x g = 13.7 N for every rover (= .47 of weight at 3 kg) else NONE
         2 screw >= 25 N -> SCREW ; 3 scoop (as 104 g) >= 25 N, else NONE ; 4 letter 50/50 -> THROWN / LAID OUT"""
import numpy as np
from scipy.stats import norm
g=9.81; N=400000
# places.txt lines, settled/dug: (low, mid, high, share>=25N)
S={('long','hand09'):(2,9,40,.19),('long','hand'):(6,24,49,.48),('long','r2'):(0,1,7,.03),('long','r3'):(0,3,19,.07),
   ('long','r5'):(3,11,49,.26),('long','r10'):(6,18,49,.35),
   ('short','hand09'):(0,4,15,.04),('short','hand'):(2,10,49,.21),('short','r2'):(0,0,2,0),('short','r3'):(0,1,5,.01),
   ('dug','hand09'):(4,17,49,.35),('dug','hand'):(10,26,49,.52)}
def hold(line,u,tail):
    lo,mid,hi,p=line
    pts={0:0,tail:lo,.5:mid,1-tail:hi,1:49 if hi>15 else 2*hi}
    if 0<p<1: pts[1-p]=25
    x=sorted(pts); return np.interp(u,x,np.maximum.accumulate([pts[k] for k in x]))
def run(m=3,z=1.2816,tail=.1,free=.55,drv=(.3,1),wdoor=.7*2*g,hdoor=25.,slide=.15,point='long',by='hand',
        npull=3,scat=.3,sand=.2,score='median',order='screw',letter=.5,press=None,scale=False,stats=False):
    r=np.random.default_rng(1); W=m*g
    need=W*free*np.exp(r.normal(size=N)*np.log(1.1/.55)/z)*r.uniform(*drv,N)
    u=r.random(N)
    if by=='rover': h=hold(S[('long','r%d'%min(m,10))],u,tail)
    else:
        kg=press or min(1.5,.3*m)
        if kg>=1.5: h=hold(S[(point,'hand')],u,tail)
        else:
            h=hold(S[(point,'hand09')],u,tail)
            if kg<.85: h=h*.4  # was kg<.9: float bug (0.3*3<0.9) hit 3 kg in the first run
                # no 0.6 kg hand line: ratio of the 2 kg and 3 kg rover lines
    sc=30*np.exp(sand*r.normal(size=N))*(r.random(N)>=slide)
    def t(x):
        p=x[:,None]*np.exp(scat*r.normal(size=(N,npull)))
        return {'median':np.median,'min':np.min,'mean':np.mean}[score](p,axis=1)
    def tw(x): 
        p=x[:,None]*np.exp(scat*r.normal(size=(N,npull)))
        return {'median':np.median,'min':np.max,'mean':np.mean}[score](p,axis=1)
    hd=hdoor*m/3 if scale else hdoor
    w=tw(need)<=wdoor; a=t(h)>=hd; b=t(sc)>=hd; yes=r.random(N)<letter
    if order=='scoop': a=a&~b
    s=w&a; c=w&b&~s
    out=[100*x.mean() for x in (s,c&yes,c&~yes,~(s|c))]
    if stats:
        ok=(need<=21)&(np.maximum(h,sc)>=need); none=~(s|c)
        print('  need middle %.1f N; wheel door open %.0f%%; none although one strong enough: %.0f of 100'%(np.median(need),100*w.mean(),100*(none&ok).mean()))
        if press: 
            h9=hold(S[(point,'hand09')],u,tail); print('  of the screw ends, really strong enough pressed at 0.9 kg: %.0f%%'%(100*(h9>=need)[s].mean()))
    return np.array(out)
f=lambda x:' / '.join('%4.1f'%v for v in x)
print('FIRST RUN screw / thrown / laid out / none      published')
for m,p in {2:'12/21/22/45',3:'10/18/18/54',5:'18/7/7/68',10:'5/2/2/91',20:'1/0/0/98'}.items(): print('%3d kg '%m,f(run(m,stats=True)),'   ',p)
print('3 kg, pressed 1.5 kg (published screw 30, 23% really strong)',f(run(press=1.5,stats=True)))
print("README one-at-a-time rows, 3 kg")
for n,p,k in [('free .35','13/22/22/43',dict(free=.35)),('free .80','7/12/12/69',dict(free=.8)),('driven .1-.6','13/22/22/43',dict(drv=(.1,.6))),
  ('driven .6-1','9/15/15/61',dict(drv=(.6,1))),('slide 5','10/20/20/50',dict(slide=.05)),('slide 40','10/13/13/65',dict(slide=.4)),('dug bed','19/15/15/50',dict(point='dug'))]:
  print(' %-14s'%n,f(run(**k)),'  ',p)
print('OTHER READINGS (change against first run, points)')
A=[('range is 5-95 %',dict(z=1.645,tail=.05)),('short point',dict(point='short')),('screw set by rover, not hand',dict(by='rover')),
 ('one pull',dict(npull=1)),('worst of three',dict(score='min')),('mean of three',dict(score='mean')),('30 % is a difference: sd .21',dict(scat=.3/2**.5)),
 ('no test scatter',dict(scat=1e-9)),('wheel door 12 N',dict(wdoor=12.)),('wheel door 21 N (winch)',dict(wdoor=21.)),('wheel door 0.7 of weight, any rover',None),
 ('hold door 21 N',dict(hdoor=21.)),('hold door 30 N',dict(hdoor=30.)),('hold door grows with weight (25 N at 3 kg)',dict(scale=True)),
 ('scoop asked before screw',dict(order='scoop')),('no sand-to-sand spread',dict(sand=1e-9))]
for n,k in A:
  print(' '+n)
  for m in (2,3,5,10,20):
    kk=k if k is not None else dict(wdoor=.7*m*g)
    q=run(m,**kk); print('   %2d kg'%m,f(q),'  change',' '.join('%+.1f'%v for v in q-run(m)))
