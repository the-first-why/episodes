/* 这台电脑：处理器逐个 NAND gate 计算；内存和寄存器的存取由数组代替，没有逐门算。 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "cpu.h"
static unsigned char v[NW];                       /* 每根线现在是 0 还是 1 */
static unsigned short rom[32768], ram[32768];
static int A, D, PC;
static void put(const int *w, int x) { for (int i = 0; i < 16; i++) v[w[i]] = (x >> i) & 1; }
static int get(const int *w) { int x = 0; for (int i = 0; i < 16; i++) x |= v[w[i]] << i; return x; }
static void step(int reset) {                     /* 执行一条指令 */
    put(wA, A); put(wD, D); put(wPC, PC); put(wINS, rom[PC]); put(wMI, ram[A & 32767]); v[wRST] = reset;
    for (int i = 0; i < NG; i++) v[G[i][2]] = !(v[G[i][0]] & v[G[i][1]]);   /* 唯一的运算：NAND */
    if (v[wWM]) ram[A & 32767] = get(wOUT);
    int a = get(wNA), d = get(wND), p = get(wNPC); A = a; D = d; PC = p;
}
