"""用 NAND gate 搭一个 16 位处理器，把接线表写进 cpu.h。
指令格式照《计算机系统要素》（The Elements of Computing Systems）里的 Hack 电脑，电路是我们自己搭的。"""
from gates import *


def add16(a, b):
    out, c = [], None
    for i in range(16):
        s, c = half_add(a[0], b[0]) if i == 0 else full_add(a[i], b[i], c)
        out.append(s)
    return out


def inc16(a):                                       # 加一
    out, c = [not_(a[0])], a[0]
    for i in range(1, 15):
        s, c = half_add(a[i], c)
        out.append(s)
    return out + [xor(a[15], c)]


def alu(x, y, zx, nx, zy, ny, f, no):               # 运算器：六根控制线决定做什么
    nzx = not_(zx); x = [xor(and_(v, nzx), nx) for v in x]
    nzy = not_(zy); y = [xor(and_(v, nzy), ny) for v in y]
    s = add16(x, y)
    a = [and_(p, q) for p, q in zip(x, y)]
    out = [xor(v, no) for v in mux16(a, s, f)]
    t = out
    while len(t) > 1: t = [or_(t[i], t[i + 1]) for i in range(0, len(t), 2)]
    return out, not_(t[0]), out[15]                 # 结果，是不是零，是不是负


def bus(): return [N.wire() for _ in range(16)]


A, D, PC, INS, MEM = bus(), bus(), bus(), bus(), bus()   # 三个寄存器、当前指令、从内存读到的数
RST = N.wire()

is_c = INS[15]
out, zero, neg = alu(D, mux16(A, MEM, INS[12]), INS[11], INS[10], INS[9], INS[8], INS[7], INS[6])
load_a, load_d, write_m = or_(not_(is_c), INS[5]), and_(is_c, INS[4]), and_(is_c, INS[3])
positive = and_(not_(zero), not_(neg))
jump = and_(is_c, or_(or_(and_(INS[2], neg), and_(INS[1], zero)), and_(INS[0], positive)))
run = not_(RST)
next_pc = [and_(p, run) for p in mux16(inc16(PC), A, jump)]
next_a = mux16(A, mux16(INS, out, is_c), load_a)
next_d = mux16(D, out, load_d)

if __name__ == '__main__':
    logic, regs = len(N.g), 48 * 8                  # 寄存器共 48 位，每位的触发器折合 8 个
    print(f'处理器：逻辑 {logic} 个，寄存器 {regs} 个，合计 {logic + regs} 个 NAND gate')
    words = 16384                                   # 内存：每位触发器 8 个加写入选择 3 个，再加读出选择
    print(f'内存 {words} 个数：{words * 16 * 11 + (words - 1) * 16 * 3} 个 NAND gate')
    with open('cpu.h', 'w') as f:
        f.write('#define NW %d\n#define NG %d\nstatic const int G[NG][3]={%s};\n' % (N.n, logic, ','.join('{%d,%d,%d}' % g for g in N.g)))
        for name, v in dict(A=A, D=D, PC=PC, INS=INS, MI=MEM, OUT=out, NA=next_a, ND=next_d, NPC=next_pc).items():
            f.write('static const int w%s[16]={%s};\n' % (name, ','.join(map(str, v))))
        f.write('#define wWM %d\n#define wRST %d\n' % (write_m, RST))
