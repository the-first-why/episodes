"""重做片中的对照实验。需要 numpy，先把 net.py 放在同一个文件夹。
运行：python experiments.py            全部实验，几分钟
     python experiments.py rules       只做一项：rules / loss / dot / weights / two
     python experiments.py cell 14     片中的网络，灰点放在第 14 格（从 0 数到 24，先左右后上下）"""
import random, sys
import numpy as np
import net

# ---------- 数据 ----------
def arrays(kind):
    x, t, digit = zip(*net.load(kind))
    return np.array(x), np.array(t, float), np.array(digit)

X, T, _ = arrays('train')
TRAIN, UNUSED = (X[:2000], T[:2000]), (X[2000:], T[2000:])    # 没用过的 34,017 张，专门用来挑学习率
TX, TT, TD = arrays('t10k')                                   # 测试图只用来报成绩
ONES, TWOS = TX[TD == 1], TX[TD == 2]

# ---------- 一次练很多个网络，每个用自己的随机起点；更新的公式和顺序与 net.py 相同 ----------
relu = lambda z: np.maximum(z, 0), lambda z: (z > 0) * 1.0
CURVES = {'relu': relu, 'none': (lambda z: z, np.ones_like), 'abs': (np.abs, np.sign),
          'switch': (lambda z: (z > 0) * 1.0, np.zeros_like)}

def train(seeds, curve='relu', loss='square', rate=0.02, bias=True, same_start=False):
    f, slope = CURVES[curve]
    W, v = [], []
    for s in seeds:
        random.seed(s)
        r = lambda: random.randint(-5, 5) / 10
        w, u = [[r() for _ in range(25)] for _ in range(3)], [r() for _ in range(3)]
        W.append([w[0]] * 3 if same_start else w)
        v.append([u[0]] * 3 if same_start else u)
    W, v = np.array(W), np.array(v)
    b, c = np.zeros(v.shape), np.zeros(len(v))
    with np.errstate(all='ignore'):
        for _ in range(20):
            for x, t in zip(*TRAIN):
                z = W @ x + b
                h = f(z)
                out = (v * h).sum(1) + c
                d_out = 2 * (out - t) if loss == 'square' else -t / (1 + np.exp(t * out))
                d_z = d_out[:, None] * v * slope(z)
                v -= rate * d_out[:, None] * h
                W -= rate * d_z[:, :, None] * x
                if bias:
                    b -= rate * d_z
                    c -= rate * d_out
    return W, b, v, c, f

def output(nets, x):
    W, b, v, c, f = nets
    return np.concatenate([np.einsum('nk,nki->ni', v, f(W @ p.T + b[:, :, None])) + c[:, None]
                           for p in np.array_split(x, 1 + len(x) // 4000)], 1)

def accuracy(nets, x, t):
    return ((output(nets, x) > 0) == (t > 0)).mean(1)

def ones_with_dot(nets, cell=14):
    """每张 1 的右边中间那一格（第 15 格）至少涂到 0.5，还能答对多少"""
    x = ONES.copy()
    x[:, cell] = np.maximum(x[:, cell], 0.5)
    return (output(nets, x) > 0).mean(1)

def danger(nets, cell=14):
    """不看任何图，只看 6 个权重：右边那一格的 3 个权重，乘上通往输出的 3 个权重（推向偶数的不算）"""
    W, _, v = nets[:3]
    return (np.maximum(v, 0) * W[:, :, cell]).sum(1)

# ---------- 实验 ----------
def rules():
    print('\n一、每次只换一条规则，200 个随机起点，测试成绩的中位数')
    for name, options in [('原来', {}), ('拿掉弯', dict(curve='none')), ('换成开关', dict(curve='switch')),
                          ('起点相同', dict(same_start=True)), ('学习率 × 5', dict(rate=0.1)),
                          ('去掉偏置', dict(bias=False)), ('取绝对值', dict(curve='abs'))]:
        a = accuracy(train(range(200), **options), TX, TT)
        print(f'  {name}\t{np.median(a):.1%}')

def loss():
    print('\n二、两种误差，各自挑学习率（用没用过的训练图挑，再到测试图上报成绩）')
    for kind, name in [('square', '平方'), ('cross-entropy', '交叉熵')]:
        best = None
        for rate in (0.2, 0.1, 0.05, 0.03, 0.02, 0.01, 0.005):
            nets = train(range(200), loss=kind, rate=rate)
            score = np.median(accuracy(nets, *UNUSED))
            if best is None or score > best[0]: best = score, rate, np.median(accuracy(nets, TX, TT))
        print(f'  {name}\t学习率 {best[1]}\t测试 {best[2]:.1%}')

def dot():
    print('\n三、同样的 200 个网络，给每一张 1 加同一个灰点')
    nets = train(range(200))
    good, left = accuracy(nets, TX, TT) >= 0.95, ones_with_dot(nets)
    print(f'  成绩 95% 以上 {good.sum()} 个；其中剩下不到一成 {(left[good] < 0.1).sum()} 个，'
          f'还能答对一半以上 {(left[good] >= 0.5).sum()} 个，最多 {left[good].max() * len(ONES):.0f} 张')

def weights():
    print('\n四、只用 6 个权重，不看图，给 200 个新网络（起点 200 到 399）排队')
    nets = train(range(200, 400))
    good, left, score = accuracy(nets, TX, TT) >= 0.95, ones_with_dot(nets), danger(nets)
    order = left[good][np.argsort(-score[good])]
    print(f'  成绩 95% 以上 {good.sum()} 个；还能答对一半以上的，排在第 {[int(i) + 1 for i in np.where(order >= 0.5)[0]]}')

def two():
    print('\n五、片中这个网络（起点 8）怎么答对 2')
    nets = train([8])
    W, b, v, c, f = nets
    h, right = f(W[0] @ TWOS.T + b[0][:, None]), output(nets, TWOS)[0] <= 0
    print(f'  最后的偏置 {c[0]:.2f}；答对 {right.sum()} 张，其中前两个神经元都输出 0 的 {(right & (h[:2] == 0).all(0)).sum()} 张')

def cell(k):
    left = ones_with_dot(train([8]), k)[0] * len(ONES)
    print(f'  灰点放在第 {k} 格，{len(ONES)} 张 1 里还答对 {left:.0f} 张')

if __name__ == '__main__':
    if sys.argv[1:2] == ['cell']: sys.exit(cell(int(sys.argv[2])))
    todo = dict(rules=rules, loss=loss, dot=dot, weights=weights, two=two)
    for name in sys.argv[1:] or todo: todo[name]()
