"""两个输入、一个输出的门一共 16 种。哪几种单独一种就能搭出全部 16 种？
条件：手里只有两根输入线，不另外给固定的 0 和 1。"""
A, B = 0b1100, 0b1010                               # 两个输入在四种情况下的取值（真值表压成一个数）

alone = []
for gate in range(16):
    f = lambda x, y: sum((gate >> (((x >> i) & 1) * 2 + ((y >> i) & 1)) & 1) << i for i in range(4))
    made = {A, B}
    while True:                                     # 把已经有的线两两接进去，直到搭不出新的
        more = made | {f(x, y) for x in made for y in made}
        if more == made: break
        made = more
    if len(made) == 16: alone.append(gate)

names = {0b0111: 'NAND', 0b0001: 'NOR'}
print('单独一种就够的门：', '、'.join(names[g] for g in alone))
