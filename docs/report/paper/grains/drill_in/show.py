import csv,glob,os,sys,numpy as np
H="name angle push rpm d mu mur st mud std k seed dt dens N L tip turns tmax lifted back note".split(',')[0].split()
def rows(): return [dict(zip(H,r)) for r in csv.reader(open('r/sum.csv'))]
def ts(n): return np.genfromtxt('r/%s.csv'%n,delimiter=',',names=True)
if __name__=='__main__':
    done={os.path.basename(r['name']):r for r in rows()} if os.path.exists('r/sum.csv') else {}
    print('%-26s %5s %6s | depth along (mm) after 1 2 4 6 8 10 turns      | last 2 turns mm/turn | torque mNm max'%('case','state','turns'))
    for l in open('jobs.txt'):
        n=l.split()[0][5:]
        if not os.path.exists('r/%s.csv'%n): continue
        try: a=ts(n)
        except Exception: continue
        if a.size<3: continue
        t=a['turns']; L=a['depth_along_mm']; x=t if t[-1]>.1 else a['t_s']/.6
        v=(L[-1]-np.interp(x[-1]-2,x,L))/min(2,x[-1]); print('%-26s %5s %6.2f |'%(n,'done' if n in done else 'runs',t[-1]),' '.join('%5.1f'%np.interp(k,x,L) if x[-1]>=k-.05 else '    -' for k in (1,2,4,6,8,10)),'| end %5.1f | %5.2f | %6.2f'%(L[-1],v,a['torque_Nm'].max()*1e3), done[n]['lifted']+' cm3 up' if n in done else '')
