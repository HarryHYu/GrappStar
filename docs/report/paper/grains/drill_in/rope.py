"""Rope pull -> push along ONE drill, by the project's lever sum (docs/next_version/drill_bite/tricks/sit.py), arms on their stops (49.75 deg). Calculated, not measured.
The drill's angle to the ground then follows from how deep the points are. Also: the pull at which the dart tips back over its points, and the pull at which it slides if the points hold nothing."""
import sys,json,math,numpy as np; sys.path.insert(0,sys.argv[1]); import sit
def at(angle):
    a,b=0.,46.5
    for _ in range(40):
        m=(a+b)/2; q=sit.levers(sit.STOP,False,sink=m)
        if q is None or q['drill_deg']>angle: b=m
        else: a=m
    return a
o={}
for ang in (27,35,45,49.5):
    s=at(ang); q0=sit.levers(sit.STOP,False,sink=s); tipb=next((p for p in np.arange(0,12,.02) if sit.levers(sit.STOP,False,pull=p,sink=s)['over']),None)
    P=np.arange(0,tipb+.001,.05) if tipb else np.arange(0,12,.05); al=[sit.levers(sit.STOP,False,pull=p,sink=s)['along'] for p in P]
    o[ang]=dict(points_deep_mm=round(s,1),thread_in_mm=round(s/math.sin(math.radians(ang)),1),tips_back_N=None if tipb is None else round(float(tipb),2),pull=[round(float(p),2) for p in P],along=[round(float(x),3) for x in al])
    print('%4.1f deg: points %4.1f mm deep, %4.1f mm of thread in, tips back at %s N; push along one drill at rope 0/0.5/1/1.5/2/3/4/5 N:'%(ang,s,s/math.sin(math.radians(ang)),o[ang]['tips_back_N']),[round(float(np.interp(p,P,al)),2) if p<=P[-1] else 'tips' for p in (0,.5,1,1.5,2,3,4,5)])
print('slides, points holding nothing, friction 0.4 / 0.6 / 0.8:',[round(m*sit.W/(math.cos(math.radians(8))+m*math.sin(math.radians(8))),2) for m in (.4,.6,.8)],'N; weight',round(sit.W,2))
json.dump(o,open('rope.json','w'))
