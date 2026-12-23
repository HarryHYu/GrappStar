"""img/nose.png  python nose_picture.py"""
from nose import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; plt.rcParams['font.family']=['Liberation Sans']; plt.rcParams['font.size']=11
f,ax=plt.subplots(1,2,figsize=(11,3.3),width_ratios=(1.5,1)); BL,OR='#257de0','#f47230'
for x,c,a,l in ((1.5,OR,1.,'new: keel 1.5 times as thick'),(1.,BL,1.,'before')):
    p=par(.6,keelx=x); b=parts(p)[0]; s=b.section(plane_origin=[0,0,0],plane_normal=[0,1,0]); q=max((Polygon(np.asarray(d)[:,[0,2]]) for d in s.discrete),key=lambda g:g.area); ax[0].fill(*q.exterior.xy,color=c,label=l,lw=0)
    u=p['L']-28; s=b.section(plane_origin=[u,0,0],plane_normal=[1,0,0]); q=max((Polygon(np.asarray(d)[:,1:]) for d in s.discrete),key=lambda g:g.area); ax[1].fill(*q.exterior.xy,color=c,lw=0)
ax[0].set_title('Blade from the side, 61 g size (height drawn 4 times too large)',loc='left',fontsize=11,weight='bold'); ax[1].set_title('Cut 28 mm behind the nose',loc='left',fontsize=11,weight='bold')
ax[0].set_aspect(4); ax[1].set_aspect(4); ax[0].legend(frameon=False,loc='upper center',ncol=2,bbox_to_anchor=(.5,-.28)); ax[0].set_xlabel('mm from the rear'); ax[1].set_xlabel('mm'); ax[0].set_ylabel('mm'); ax[0].annotate('same thin edge',(100,-.3),(74,2.2),arrowprops=dict(arrowstyle='-',color='#555'))
for a in ax: a.spines[['top','right']].set_visible(False)
ax[0].set_ylim(-5,4); ax[1].set_ylim(-5,4); f.tight_layout(); f.savefig('img/nose.png',dpi=120)
