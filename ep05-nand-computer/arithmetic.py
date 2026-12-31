"""只用 nand() 做减、乘、除、比大小，8 位以内的数全部试一遍。"""
def nand(a,b): return 1-(a&b)
def no(a): return nand(a,a)
def an(a,b): return no(nand(a,b))
def fa(a,b,c):
    n=nand(a,b);x=nand(nand(a,n),nand(b,n));m=nand(x,c)
    return nand(nand(x,m),nand(c,m)),nand(n,m)
bits=lambda v,n:[v>>i&1 for i in range(n)]
val=lambda b:sum(x<<i for i,x in enumerate(b))
def add(a,b,c=0):
    o=[]
    for x,y in zip(a,b): s,c=fa(x,y,c);o.append(s)
    return o,c
def sub(a,b): return add(a,[no(x) for x in b],1)   # 每位取反再加一；进位 1 表示够减
def mul(a,b):
    n=len(a);r=[0]*2*n
    for i in range(n): r,_=add(r,[0]*i+[an(x,b[i]) for x in a]+[0]*(n-i))
    return r
def div(a,b):
    n=len(a);r=[0]*(n+1);q=[0]*n;b=b+[0]
    for i in reversed(range(n)):
        r=[a[i]]+r[:-1];d,ok=sub(r,b);q[i]=ok
        r=[nand(nand(x,ok),nand(y,no(ok))) for x,y in zip(d,r)]
    return q,r
bad=0
for a in range(256):
    for b in range(256):
        A,B=bits(a,8),bits(b,8)
        s,c=sub(A,B);bad+=val(s)!=(a-b)%256;bad+=c!=(a>=b)
        bad+=val(mul(A,B))!=a*b
        if b: q,r=div(A,B);bad+=(val(q),val(r))!=divmod(a,b)
print('减、乘、除、比大小：8 位以内全部试过，不一致', bad)
