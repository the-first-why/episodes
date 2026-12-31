/* 在这台电脑上玩俄罗斯方块。按键由一个写在外面的小程序来按：它看屏幕内存，挑落点，只改“键盘”那一个数。
   ./play        跑完 6000 帧，报出数字
   ./play show   在终端里看着它玩 */
#define _DEFAULT_SOURCE
#include <unistd.h>
#include "machine.h"
#include "rom.h"
#define SCREEN 8192
#define KEYBOARD 24576
static int g[21][12];
static int hit(int p, int r, int pos) {
    for (int k = 0; k < 4; k++) { int o = pos + RT[p][r][k]; if (o < 0 || o >= 336 || (o % 16) > 11 || g[o / 16][o % 16]) return 1; }
    return 0;
}
static void paint(int p, int r, int pos, int c) { for (int k = 0; k < 4; k++) { int o = pos + RT[p][r][k]; g[o / 16][o % 16] = c; } }
static double score_board(void) {                 /* 越矮、越平、洞越少，分越高 */
    int full = 0, hole = 0, sum = 0, bump = 0, prev = 0;
    for (int y = 0; y < 20; y++) { int a = 1; for (int x = 1; x < 11; x++) a &= !!g[y][x]; full += a; }
    for (int x = 1; x < 11; x++) {
        int h = 0;
        for (int y = 0; y < 20; y++) { if (g[y][x]) { if (!h) h = 20 - y; } else if (h) hole++; }
        sum += h; if (x > 1) bump += abs(h - prev); prev = h;
    }
    return -0.51 * sum + 0.76 * full - 0.72 * hole - 0.18 * bump;
}
int main(int argc, char **argv) {
    int show = argc > 1 && !strcmp(argv[1], "show"), rot = 0, col = 0;
    long n = 0, frames = 0, pieces = 0;
    for (int i = 0; i < NROM; i++) rom[i] = R[i];
    step(1); A = D = PC = 0;
    clock_t t = clock();
    while (frames < 6000) {
        if (PC == L_SPAWN) pieces++;
        if (PC == L_FRAME) {
            frames++;
            int p = ram[V_pc], r = ram[V_rot], pos = ram[V_pos] - SCREEN;
            for (int y = 0; y < 21; y++) for (int x = 0; x < 12; x++) g[y][x] = ram[SCREEN + y * 16 + x];
            if (show) {
                printf("\033[H\033[2J");
                for (int y = 0; y < 21; y++) { for (int x = 0; x < 12; x++) printf("%s", g[y][x] ? "██" : " ."); puts(""); }
                printf("消行 %d   方块 %ld   指令 %ld\n", ram[V_score], pieces, n); fflush(stdout); usleep(60000);
            }
            paint(p, r, pos, 0);
            if (pos / 16 <= 0) {                  /* 新方块刚出来：试遍所有落点 */
                double best = -1e9;
                for (int rr = 0; rr < 4; rr++) for (int x = 1; x < 11; x++) {
                    int q = x; if (hit(p, rr, q)) continue;
                    while (!hit(p, rr, q + 16)) q += 16;
                    paint(p, rr, q, 1); double s = score_board(); paint(p, rr, q, 0);
                    if (s > best) { best = s; rot = rr; col = x; }
                }
            }
            int x = pos % 16;
            ram[KEYBOARD] = r != rot ? 3 : x > col ? 1 : x < col ? 2 : 0;   /* 3 转，1 左，2 右 */
        }
        step(0); n++;
    }
    printf("%ld 帧，%ld 个方块，消 %d 行\n执行 %ld 条指令，NAND 计算 %lld 次，用时 %.1f 秒\n",
           frames, pieces, ram[V_score], n, (long long)n * NG, (double)(clock() - t) / CLOCKS_PER_SEC);
    return 0;
}
