import ctypes as c, random, csv, itertools, statistics as st, time
dll=c.CDLL('./trial.dll')
M=2**32-1
N,R=16384,256
fs=[dll.original,dll.div_up,dll.guarded,dll.broken]
for f in fs:
    f.restype=c.c_uint32
    f.argtypes=[c.c_uint32]*2
def verify(n,d):
    ref=-(-n//d)
    for f in fs[:3]:
        y=f(n,d)
        assert y==ref,(n,d,f.__name__,y,ref)
    return ref
print("broken 2,MAX",fs[-1](2,M),"expected",verify(2,M))
assert fs[-1](2,M)==0
edges=[0,1,2,3,9,10,11,2**31-1,2**31,2**31+1,M-2,M-1,M]
for n,d in itertools.chain(itertools.product(range(256),range(1,256)),itertools.product(edges,edges[1:])):
    verify(n,d)
out=open('times.csv','w',newline='')
w=csv.writer(out)
w.writerow(['seed','stratum','variant','pair','order','baseline_ns','candidate_ns'])
med=st.median
for seed in (303,404):
    rng=random.Random(seed)
    for group in ('full','small','zeros','ten'):
        ns=[rng.randrange(65536 if group=='small' else M+1) for _ in range(N)]
        ds=[rng.randint(1,256 if group=='small' else M) for _ in range(N)]
        if group=='zeros': ns=[0 if rng.randrange(2) else n for n in ns]
        if group=='ten': ds=[10]*N
        target=sum(map(verify,ns,ds))*R
        args=((c.c_uint32*N)(*ns),(c.c_uint32*N)(*ds),N,R)
        def run(fn):
            f=getattr(dll,fn+('t' if group=='ten' else ''))
            f.restype=c.c_uint64
            start=time.perf_counter_ns()
            result=f(*args)
            duration=time.perf_counter_ns()-start
            assert result==target
            return duration
        for variant in 'bc':
            run('a');run(variant)
            A=[];B=[];P=[]
            for i in range(16):
                order='AB' if i%2==0 else 'BA'
                times={k:run('a' if k=='A' else variant) for k in order}
                a,b=times['A'],times['B']
                w.writerow([seed,group,variant,i,order,a,b])
                A.append(a/N/R);B.append(b/N/R);P.append(100*(1-b/a))
            q=st.quantiles(P,method='inclusive')
            print(seed,group,variant,*[round(x,3) for x in (med(A),med(B),med([a-b for a,b in zip(A,B)]),med(P),q[0],q[2],med(P[::2]),med(P[1::2]))],sum(p>0 for p in P),flush=True)
out.close()
