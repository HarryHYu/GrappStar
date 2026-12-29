#!/bin/bash
# one line of jobs.txt; the bed is made once for every angle, grain size, seed and box
eval "declare -A P"; for w in $@; do P[${w%%=*}]=${w#*=}; done; n=${P[name]}; [ -f r/$n.done ] && exit 0
b=beds/b_${P[muprep]:-0.2}_${P[angle]}_${P[lmax]:-x}_${P[angle2]:-x}_${P[d]:-0.003}_${P[seed]:-1}_${P[wall]:-0.08}.bin; mkdir -p beds; exec 9>$b.lock; flock 9; [ -f $b ] || ./drill_dem ${@:2} st=0 bed=$b bedonly=1 out=r/bed > r/bed_$n.log 2>&1; flock -u 9
./drill_dem ${@:2} bed=$b out=r/$n sum=r/sum.csv > r/$n.log 2>&1 && touch r/$n.done
