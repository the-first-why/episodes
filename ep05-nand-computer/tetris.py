"""俄罗斯方块，用这台电脑的机器指令写成，输出 rom.h。
屏幕是内存的一段：RAM[8192 + 行 * 16 + 列]，一个数管一个格子。键盘是 RAM[24576]。
前半是几个小工具（把“变量加一”这样的话翻成指令），后半是游戏。"""
code=[];lab={};var={};nl=[0]
def A(x): code.append(('A',x))
def C(s): code.append(('C',s))
def V(n):
    if n not in var: var[n]=16+len(var)
    return var[n]
def ld(e):                      # D = 常数 / 变量
    if isinstance(e,int):
        if e<0: A(-e-1); C('D=!A')
        else: A(e); C('D=A')
    else: A(V(e)); C('D=M')
def st(n): A(V(n)); C('M=D')
def let(n,e): ld(e); st(n)
def add(n,e): ld(e); A(V(n)); C('M=D+M')
def L(n): lab[n]=len(code)
def new(): nl[0]+=1; return 'L%d'%nl[0]
def jmp(l): A(l); C('0;JMP')
def ifne(a,b,l): sub(a,b); A(l); C('D;JNE')
def ifeq(a,b,l): sub(a,b); A(l); C('D;JEQ')
def ifge(a,b,l): sub(a,b); A(l); C('D;JGE')
def sub(a,b):
    if b==0: ld(a); return
    ld(b); A(V('_t')); C('M=D'); ld(a); A(V('_t')); C('D=D-M')
def peek(n,*es):                # n = RAM[sum es]
    ld(es[0])
    for e in es[1:]: add_d(e)
    C('A=D'); C('D=M'); st(n)
def add_d(e):
    if isinstance(e,int): A(e); C('D=D+A')
    else: A(V(e)); C('D=D+M')
def poke(val,*es):
    ld(es[0])
    for e in es[1:]: add_d(e)
    A(V('_p')); C('M=D'); ld(val); A(V('_p')); C('A=M'); C('M=D')
SCR=8192;TB=2048
P=['IIII','OO/OO','TTT/.T.','SS./.SS','.ZZ/ZZ.','JJJ/..J','LLL/L..']
def rots(s):
    c=[(y,x) for y,r in enumerate(s.split('/')) for x,ch in enumerate(r) if ch!='.'];o=[]
    for _ in range(4):
        o.append(sorted(c)); c=[(x,-y) for y,x in c]; my=min(y for y,_ in c);mx=min(x for _,x in c);c=[(y-my,x-mx) for y,x in c]
    return o
RT=[[[y*16+x for y,x in r] for r in rots(p)] for p in P]
calls=[]
def call(f):                    # 子程序: 返回地址放变量
    r=new(); A(r); C('D=A'); st('ret_'+f); jmp(f); L(r)
def ret(f): A(V('ret_'+f)); C('A=M'); C('0;JMP')
# ---- 开始 ----
for i,p in enumerate(RT):
    for r in range(4):
        for k in range(4): poke(p[r][k],TB+i*16+r*4+k)
let('seed',3)
L('newgame'); let('i',0)
L('clr'); poke(0,SCR,'i'); add('i',1); ifne('i',21*16,'clr')
let('i',0)
L('wall'); poke(-1,SCR,'i'); poke(-1,SCR+11,'i'); add('i',16); ifne('i',21*16,'wall')
let('i',0)
L('floor'); poke(-1,SCR+20*16,'i'); add('i',1); ifne('i',12,'floor')
let('score',0)
L('spawn'); add('seed',5)
L('m7'); 
q=new(); ld('seed'); A(7); C('D=D-A'); A(q); C('D;JLT'); st('seed'); jmp('m7'); L(q)
let('pc','seed'); let('rot',0); let('pos',SCR+4); let('tp','pos'); let('tr',0); call('hit')
ifne('h',0,'newgame'); let('col',-1); call('draw')
L('frame'); add('tick',1); peek('key',24576)
let('tp','pos'); let('tr','rot')
a,b,c_,d=new(),new(),new(),new()
ifne('key',1,a); add('tp',-1); L(a)
ifne('key',2,b); add('tp',1); L(b)
ifne('key',3,c_); add('tr',1); ifne('tr',4,c_); let('tr',0); L(c_)
let('col',0); call('draw'); call('hit'); ifne('h',0,d); let('pos','tp'); let('rot','tr'); L(d)
let('tp','pos'); let('tr','rot'); add('tp',16); call('hit')
let('col',-1); ifne('h',0,'lock'); let('pos','tp'); call('draw'); jmp('frame')
L('lock'); call('draw'); 
let('row',SCR+19*16)
L('chk'); let('i',1)
L('ck2'); peek('x','row','i'); ifeq('x',0,'nofull'); add('i',1); ifne('i',11,'ck2')
add('score',1); let('w','row')
L('sh'); let('i',1)
L('sh2'); ld('w'); add_d('i'); A(16); C('D=D-A'); C('A=D'); C('D=M'); st('x'); poke('x','w','i'); add('i',1); ifne('i',11,'sh2')
add('w',-16); ifne('w',SCR,'sh')
jmp('chk')
L('nofull'); add('row',-16); ifne('row',SCR,'chk')
jmp('spawn')
def cell():  # o = tp + table[pc*16+tr*4+k]
    pass
def loop(pv,rv,body,name):
    let('k',0); l='lp_'+name; L(l)
    ld(rv); A(V('q')); C('M=D'); C('D=D+M'); C('M=D'); C('D=D+M'); st('q')      # q=4*rot
    ld('pc')
    for _ in range(4): A(V('_t')); C('M=D'); C('D=D+M')
    add_d('q'); add_d('k'); A(TB); C('D=D+A'); C('A=D'); C('D=M'); add_d(pv); st('o'); body(); add('k',1); ifne('k',4,l)
L('hit'); let('h',0)
def b1(): 
    z=new(); peek('x','o'); ifeq('x',0,z); let('h',1); L(z)
loop('tp','tr',b1,'hit'); ret('hit')
L('draw'); loop('pos','rot',lambda:poke('col','o'),'draw'); ret('draw')
comp={'!A':'0110001','D+M':'1000010','D-M':'1010011','D-A':'0010011','D+A':'0000010','D+1':'0011111','A':'0110000','M':'1110000','D':'0001100','0':'0101010'}
jm=dict(zip(['','JGT','JEQ','JGE','JLT','JNE','JLE','JMP'],range(8)))
rom=[]
for t,s in code:
    if t=='A': rom.append(lab[s] if isinstance(s,str) else s)
    else:
        j='';dst=''
        if ';' in s: s,j=s.split(';')
        if '=' in s: dst,s=s.split('=')
        rom.append(int('111'+comp[s]+''.join('1' if x in dst else '0' for x in 'ADM')+format(jm[j],'03b'),2))
print('俄罗斯方块：%d 条指令，%d 个变量' % (len(rom), len(var)))
open('rom.h','w').write('static const unsigned short R[%d]={%s};\n'%(len(rom),','.join(map(str,rom)))+''.join('#define V_%s %d\n'%(k,v) for k,v in var.items())+'#define L_FRAME %d\n#define L_SPAWN %d\n#define L_NEW %d\n#define NROM %d\nstatic const int RT[7][4][4]={%s};\n'%(lab['frame'],lab['spawn'],lab['newgame'],len(rom),','.join('{'+','.join('{'+','.join(map(str,r))+'}' for r in p)+'}' for p in RT)))
