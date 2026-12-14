import random, json, sys
sys.setrecursionlimit(10000)
def solve(n, pairs):
    # pairs: list of ((r,c),(r,c)); returns list of paths or None
    grid=[[-1]*n for _ in range(n)]
    for i,(a,b) in enumerate(pairs):
        grid[a[0]][a[1]]=i; grid[b[0]][b[1]]=i
    paths=[[a] for a,b in pairs]
    done=[False]*len(pairs)
    import time; t0=time.time()
    def nb(r,c):
        for dr,dc in((1,0),(-1,0),(0,1),(0,-1)):
            rr,cc=r+dr,c+dc
            if 0<=rr<n and 0<=cc<n: yield rr,cc
    def rec():
        if time.time()-t0>8: raise TimeoutError
        # pick unfinished color with fewest options
        best=None
        for i in range(len(pairs)):
            if done[i]: continue
            r,c=paths[i][-1]
            opts=[(rr,cc) for rr,cc in nb(r,c) if grid[rr][cc]==-1 or (rr,cc)==pairs[i][1]]
            if best is None or len(opts)<len(best[1]): best=(i,opts)
        if best is None:
            return all(grid[r][c]!=-1 for r in range(n) for c in range(n))
        i,opts=best
        # dead cell check
        for r in range(n):
            for c in range(n):
                if grid[r][c]==-1:
                    f=sum(1 for rr,cc in nb(r,c) if grid[rr][cc]==-1 or any((paths[k][-1]==(rr,cc) or pairs[k][1]==(rr,cc)) and not done[k] for k in range(len(pairs))))
                    if f<2: return False
        for rr,cc in opts:
            if (rr,cc)==pairs[i][1]:
                done[i]=True; paths[i].append((rr,cc))
                if rec(): return True
                paths[i].pop(); done[i]=False
            else:
                grid[rr][cc]=i; paths[i].append((rr,cc))
                if rec(): return True
                paths[i].pop(); grid[rr][cc]=-1
        return False
    try:
        return [list(p) for p in paths] if rec() else None
    except TimeoutError: return None
def swap(p): return [((b,a),(d,c)) for (a,b),(c,d) in p]
L1=[((0,1),(3,0)),((0,2),(4,0)),((0,3),(4,3)),((1,3),(2,2)),((3,3),(4,2))]
for name,p in(("rc",L1),("xy",swap(L1))):
    s=solve(5,p); print(name, bool(s))
def snake(n,rng):
    path=[(r,c if r%2==0 else n-1-c) for r in range(n) for c in range(n)]
    for _ in range(3000):
        # backbite
        if rng.random()<.5: path.reverse()
        r,c=path[-1]
        cand=[(r+dr,c+dc) for dr,dc in((1,0),(-1,0),(0,1),(0,-1)) if 0<=r+dr<n and 0<=c+dc<n]
        x=rng.choice(cand)
        if x==path[-2]: continue
        j=path.index(x)
        path=path[:j+1]+path[j+1:][::-1]
    return path
def gen(n,k,seed):
    rng=random.Random(seed)
    while True:
        path=snake(n,rng)
        tot=n*n
        cuts=sorted(rng.sample(range(3,tot-2),k-1))
        cuts=[0]+cuts+[tot]
        if any(cuts[i+1]-cuts[i]<3 for i in range(k)): continue
        segs=[path[cuts[i]:cuts[i+1]] for i in range(k)]
        # make sure endpoints not adjacent trivial: skip
        pairs=[(s[0],s[-1]) for s in segs]
        sol=solve(n,pairs)
        if sol: return pairs,sol
out={}
for n in(5,6,7,8):
    out[n]=[]
    for i in range(5):
        if n==5 and i==0:
            use=L1 if solve(5,L1) else swap(L1)
            out[n].append({"p":use,"s":solve(5,use)}); continue
        pairs,sol=gen(n,n if n<8 else 8,n*100+i)
        out[n].append({"p":pairs,"s":sol})
json.dump(out,open("flow/levels.json","w"))
print("ok")
