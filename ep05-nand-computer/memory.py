"""四个 NAND gate 记住一位：write=1 时写入 data，write=0 时保持。后两个首尾相接，绕成一个圈。"""
import random

nand = lambda a, b: 1 - (a & b)
q, p, expect, bad = 0, 1, 0, 0
random.seed(1)
for _ in range(100000):
    data, write = random.getrandbits(1), random.getrandbits(1)
    s = nand(data, write)
    r = nand(s, write)
    for _ in range(4):                              # 绕着圈多算几遍，直到稳定
        q = nand(s, p)
        p = nand(r, q)
    if write: expect = data
    bad += q != expect or p != 1 - expect
print('记一位：随机 10 万步，出错', bad)
