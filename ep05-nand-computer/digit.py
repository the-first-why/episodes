"""把第 2 期那个 82 个参数的网络翻成 NAND gate，再考一遍全部 6,031 张测试图。需要 numpy。"""
import os, sys
import numpy as np
from gates import *

ep02 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ep02-82-parameter-net')
sys.path.insert(0, ep02)
import net                                          # 第 2 期的代码，第一次运行会下载 MNIST（约 11 MB）

# 一、照第 2 期重新练一遍
train, test = net.load('train')[:2000], net.load('t10k')
for _ in range(20):
    for x, t, _d in train: net.train_one(x, t)
original = np.array([net.forward(x)[2] > 0 for x, _, _ in test])
truth = np.array([t > 0 for _, t, _ in test])

# 二、参数乘以 256 取整，换成整数
S = 256
W = [[round(w * S) for w in r] for r in net.W]
b = [round(v * S * 10) for v in net.b]
v_ = [round(v * S) for v in net.v]
c_ = round(net.c * S * S * 10)
X = np.array([[round(p * 10) for p in x] for x, _, _ in test])       # 亮度变成 0 到 10
BZ, BO, BW = 16, 23, 11                             # 中间结果、输出、参数各用多少位

# 三、搭电路：乘、加、ReLU。参数也是输入线，没有写死
def add(a, b):
    out, c = [], None
    for i in range(len(a) - 1):
        s, c = half_add(a[0], b[0]) if i == 0 else full_add(a[i], b[i], c)
        out.append(s)
    return out + [xor(xor(a[-1], b[-1]), c)]

zero = N.wire()
def extend(a, n): return a + [a[-1]] * (n - len(a))
def mul(u, s, n):                                   # 错开位置，加上几遍
    acc = None
    for i, ub in enumerate(u):
        row = [zero] * i + [and_(ub, q) for q in extend(s, n)[:n - i]]
        acc = row if acc is None else add(acc, row)
    return acc

params = []
def param(value, n):
    w = [N.wire() for _ in range(n)]
    params.append((w, value))
    return w

pixels = [[N.wire() for _ in range(4)] for _ in range(25)]
hidden = []
for k in range(3):
    acc = param(b[k], BZ)
    for i in range(25): acc = add(acc, mul(pixels[i], param(W[k][i], BW), BZ))
    keep = not_(acc[-1])                            # ReLU：最高位是 1 就是负数，全部变成 0
    hidden.append([and_(q, keep) for q in acc[:-1]])
acc = param(c_, BO)
for k in range(3): acc = add(acc, mul(hidden[k], param(v_[k], BW), BO))
some = acc[0]
for q in acc[1:]: some = or_(some, q)
odd = and_(not_(acc[-1]), some)                     # 大于零就答奇数
print('NAND gate', len(N.g), '个，参数', len(params), '个')

# 四、六千多张图同时逐门计算
v = np.zeros((N.n, len(test)), bool)
for i in range(25):
    for k in range(4): v[pixels[i][k]] = (X[:, i] >> k) & 1
for w, value in params:
    for k, line in enumerate(w): v[line] = (value >> k) & 1
for p, q, o in N.g: v[o] = ~(v[p] & v[q])
print('跟原来的网络答案一致', (v[odd] == original).sum(), '/', len(test))
print('正确率：原来 %.4f，NAND 版 %.4f' % ((original == truth).mean(), (v[odd] == truth).mean()))
