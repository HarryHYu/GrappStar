G="Lx=.17 Ly=.08 H=.085"; Z="xoff=.03 v=.08 angle=50 rope=5"; SD="mu=.5 mur=.125 coh=0"; MO="mu=.5 mur=.125 coh=36000"
./hold mode=pack d=5 seed=2 T=.48 out=p5_2.bin; ./hold mode=pack d=5 seed=3 T=.48 out=p5_3.bin
go(){ ./hold $2 $G $Z out=runs/$1.csv snap=runs/snap_$1 > x_$1; (echo "$2"; cat x_$1; echo "0 s") > runs/$1.log; }
go sand_a50_p100_r5_small5 "d=5 pack=ps5.bin $SD"; go moist_a50_p100_r5_small5 "d=5 pack=ps5.bin $MO"
./hold mode=pack d=3.3 seed=1 T=.40 $G out=ps33.bin; go sand_a50_p100_r5_small33 "d=3.3 pack=ps33.bin $SD"; go moist_a50_p100_r5_small33 "d=3.3 pack=ps33.bin $MO"
./hold mode=pack d=2.5 seed=1 T=.38 $G out=ps25.bin; go sand_a50_p100_r5_small25 "d=2.5 pack=ps25.bin $SD"; go moist_a50_p100_r5_small25 "d=2.5 pack=ps25.bin $MO"
