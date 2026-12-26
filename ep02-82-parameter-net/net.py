"""一个 82 个参数的神经网络：看手写的 0 到 5，判断奇数还是偶数。
只用 Python 自带的功能，不用安装任何东西。运行：python net.py"""
import gzip, os, random, urllib.request
from math import fsum   # 精确求和，各版本 Python 算出的数字一致

# ---------- 数据：MNIST 手写数字 ----------
URL = 'https://ossci-datasets.s3.amazonaws.com/mnist/'

def read(name, skip):
    if not os.path.exists(name): urllib.request.urlretrieve(URL + name, name)
    return gzip.open(name).read()[skip:]

def load(kind):
    images = read(kind + '-images-idx3-ubyte.gz', 16)
    labels = read(kind + '-labels-idx1-ubyte.gz', 8)
    data = []
    for n, digit in enumerate(labels):
        if digit > 5: continue                        # 只要 0 到 5
        x = []
        for r in range(4, 24, 4):                     # 取中间 20×20，每 4×4 格求平均，缩成 5×5
            for c in range(4, 24, 4):
                s = sum(images[n * 784 + (r + i) * 28 + c + j] for i in range(4) for j in range(4))
                x.append(round(s / 16 / 255, 1))      # 亮度 0 到 1，保留一位小数
        data.append((x, 1 if digit % 2 else -1, digit))   # 奇数的目标是 1，偶数是 -1
    return data

# ---------- 网络：25 个像素 → 3 个神经元 → 1 个输出 ----------
def forward(x):
    z = [fsum(w * p for w, p in zip(W[k], x)) + b[k] for k in range(3)]
    h = [max(0, v) for v in z]                        # ReLU：小于零就取零
    out = fsum(v[k] * h[k] for k in range(3)) + c
    return z, h, out

# ---------- 训练：看一张，改一次 ----------
def train_one(x, target):
    global c
    z, h, out = forward(x)
    d_out = 2 * (out - target)                        # 误差 (out - target)² 对输出的斜率
    for k in range(3):
        d_z = d_out * v[k] if z[k] > 0 else 0         # 往回传一层
        v[k] -= RATE * d_out * h[k]
        b[k] -= RATE * d_z
        for i in range(25): W[k][i] -= RATE * d_z * x[i]
    c -= RATE * d_out

def accuracy(data):                                   # 输出大于零就答奇数
    return sum((forward(x)[2] > 0) == (t > 0) for x, t, _ in data) / len(data)

SEED, RATE = 8, 0.02
random.seed(SEED)
rand = lambda: random.randint(-5, 5) / 10             # 起点：-0.5 到 0.5 的随机数
W = [[rand() for _ in range(25)] for _ in range(3)]   # 75 个
b = [0.0] * 3                                         # 3 个
v = [rand() for _ in range(3)]                        # 3 个
c = 0.0                                               # 1 个，合计 82 个

if __name__ == '__main__':
    train, test = load('train')[:2000], load('t10k')  # 训练图和测试图来自两份不同的文件
    print('训练图', len(train), '张，测试图', len(test), '张')
    print('训练前  测试正确率 %.4f' % accuracy(test))
    for epoch in range(1, 21):
        for x, target, _ in train: train_one(x, target)
        print('第 %2d 遍  训练 %.4f  测试 %.4f' % (epoch, accuracy(train), accuracy(test)))
