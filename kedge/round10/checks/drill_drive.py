"""moving load on the drill's thin thread and core, by hand sums (all calculated, nothing measured).  python drill_drive.py"""
import math
def core(x,longer,d0=9.6,d1=6.0,xr=45.47,xt=88.63): return d0+(d1-d0)*(x-xr)/(xt+longer-xr)
for name,D,L in (("today",16.0,0.0),("next round",13.0,4.0)):
    tip=102.63+L; print(name)
    # bending of the bare drill: the ground's reaction in the middle of the buried part, 40 N on one drill pair -> 20 N a drill, 75 N -> 37.5
    for F,what in ((20,"40 N on the dart"),(37.5,"75 N on the dart (winch stall)")):
        xs=(tip-60.7-L+tip)/2           # middle of the length in soil
        for x in (47.0,60.0): 
            d=core(x,L); I=math.pi/64*(d**4-3.1**4); M=F*(xs-x); s=M*d/2/I; ISt=math.pi/64*2.84**4; share=200*ISt/(200*ISt+2.3*I)
            print("   %-32s at x %.0f: core %.2f, bending %.0f N mm, plastic alone %.1f MPa, with the steel shaft inside %.1f MPa (layers of PLA hold about 15)"%(what,x,d,M,s,s*(1-share)))
    # thread flank pressure for the pull of the screw itself: at most the soil's shear on the thread's cylinder
    h0=(D-core(47,L))/2; h1=(D-core(88.63+L,L))/2; print("   thread height %.1f at the top to %.1f at the point"%(h0,h1))
    T=0.122; F=T*1000/(D/2)*1.0; print("   the most torque the software allows, 0.122 N m, on the edge of the thread: %.0f N in all; root shear over one turn, 0.6 to 3 thick: under %.1f MPa"%(F,F/(math.pi*9.6*2.0)))
