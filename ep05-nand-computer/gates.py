"""只用 NAND gate 搭出别的逻辑门和加法。每一个门都由 nand(a, b) 产生，没有第二种零件。"""


class Net:
    """一张接线表。g 里每一项是 (输入线, 输入线, 输出线)，按先后次序算一遍就得到结果。"""

    def __init__(self):
        self.g, self.n = [], 0

    def wire(self):
        self.n += 1
        return self.n - 1

    def nand(self, a, b):
        o = self.wire()
        self.g.append((a, b, o))
        return o


N = Net()
nand = N.nand


def not_(a): return nand(a, a)                      # 1 个
def and_(a, b): return not_(nand(a, b))             # 2 个
def or_(a, b): return nand(not_(a), not_(b))        # 3 个


def xor(a, b):                                      # 4 个
    m = nand(a, b)
    return nand(nand(a, m), nand(b, m))


def mux(a, b, s, ns):                               # 二选一：s=0 取 a，s=1 取 b；ns 是 s 的反
    return nand(nand(a, ns), nand(b, s))


def mux16(a, b, s):
    ns = not_(s)
    return [mux(x, y, s, ns) for x, y in zip(a, b)]


def half_add(a, b):                                 # 两个数相加：5 个，返回（这一位，进位）
    m = nand(a, b)
    return nand(nand(a, m), nand(b, m)), not_(m)


def full_add(a, b, c):                              # 再算上进来的一：9 个
    m = nand(a, b)
    h = nand(nand(a, m), nand(b, m))
    k = nand(h, c)
    return nand(nand(h, k), nand(c, k)), nand(k, m)
