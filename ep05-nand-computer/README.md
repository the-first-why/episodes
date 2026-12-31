# 第 5 期｜人类数字智慧的大厦，第一块砖是什么？

[科技第一问 · The First Why](../README.md) 第 5 期配套代码 ｜ [看视频](https://youtu.be/6W25nLXZplU) ｜ [YouTube 频道](https://www.youtube.com/channel/UCLMt1n5zacprfK4KmgwanIw)

从一个 NAND gate 开始，搭出 NOT、AND、OR，搭出加法和处理器，再在上面玩俄罗斯方块。最后把[第 2 期](../ep02-82-parameter-net/)练出来的小网络，也翻成 NAND gate。

*Episode 5: a 16-bit CPU built from nothing but NAND gates, simulated gate by gate, playing Tetris. Plus the neural network from Episode 2, translated into 61,092 NAND gates.*

## 看它玩

需要 Python 3 和一个 C 编译器（gcc 或 clang）。

```
python cpu.py
python tetris.py
gcc -O2 -o play play.c
./play show
```

不加 `show`，就会一口气跑完，报出片中的数字：

```
6000 帧，342 个方块，消 135 行
执行 7961823 条指令，NAND 计算 7197487992 次，用时 5.9 秒
```

用时看机器，我们用的是一台 2.1 GHz 的服务器。其余数字每次都一样。

## 文件

| 文件 | 内容 |
|---|---|
| [gates.py](gates.py) | 从 `nand` 搭出 NOT、AND、OR、XOR 和加法 |
| [universal.py](universal.py) | 16 种门逐一试过：单独一种就够的，只有 NAND 和 NOR |
| [arithmetic.py](arithmetic.py) | 减、乘、除、比大小，8 位以内全部试一遍 |
| [memory.py](memory.py) | 四个 NAND gate 绕成一个圈，记住一位 |
| [cpu.py](cpu.py) | 搭处理器，把接线表写进 `cpu.h` |
| [test_cpu.c](test_cpu.c) | 30 万条随机指令，对照指令定义 |
| [tetris.py](tetris.py) | 俄罗斯方块，1,566 条机器指令 |
| [machine.h](machine.h)、[play.c](play.c) | 一个门一个门地算，把游戏跑起来 |
| [digit.py](digit.py) | 第 2 期的网络翻成 NAND gate，考 6,031 张图。需要 numpy，第一次运行会下载 MNIST（约 11 MB） |

## 用了多少个 NAND gate

| | 个数 |
|---|---|
| NOT、AND、OR、XOR | 1、2、3、4 |
| 一位加法（算上进位） | 9 |
| 16 位加法 | 140 |
| 处理器 | 1,288（逻辑 904，寄存器 384） |
| 内存，16,384 个数 | 约 367 万 |
| 第 2 期的小网络 | 61,092 |

处理器和网络是真的搭出来、数出来的；内存是按每一位的接法乘出来的（片中按每位 14 个写成 3,670,016，程序算得更细，少 48 个）。

## 几点说明

- **哪些没有逐门算**：玩游戏时，处理器的 904 个逻辑门每一步都逐个计算；内存和寄存器的存取由数组代替。72 亿次只算了处理器这一部分。
- **按键的不是这台电脑**：`play.c` 里有一个小程序在外面看屏幕、挑落点、按键。方块怎么落、怎么转、怎么消行，是电脑自己算的。
- **网络先化成了整数**：参数乘以 256 取整。取整以后，6,031 张图的答案跟原来的网络全部一致，正确率同为 95.87%。
- **真实的芯片不是这样盖的**：它会混用很多种门，内存也用更省地方的办法。这里要说明的是，只用一种门，逻辑上就够了。

## 参考

指令格式来自 Noam Nisan 和 Shimon Schocken 的《计算机系统要素》（*The Elements of Computing Systems*）里的 Hack 电脑。电路和游戏是我们自己搭、自己写的。想从头亲手搭一遍，去作者的网站：[nand2tetris.org](https://www.nand2tetris.org/)。

## 许可

代码采用 [MIT 许可](../LICENSE)。
