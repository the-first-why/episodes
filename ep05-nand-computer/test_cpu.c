/* 拿 30 万条随机指令，对照“逐门计算”和“直接按指令定义执行”，结果应该处处一样。 */
#include "machine.h"
static int a2, d2, p2; static unsigned short r2[32768];
static void reference(void) {
    int I = rom[p2];
    if (!(I & 0x8000)) { a2 = I; p2 = (p2 + 1) & 0xffff; return; }
    int x = d2, y = (I & 0x1000) ? r2[a2 & 32767] : a2;
    if (I & 0x800) x = 0; if (I & 0x400) x = ~x; if (I & 0x200) y = 0; if (I & 0x100) y = ~y;
    int o = (I & 0x80) ? x + y : x & y; if (I & 0x40) o = ~o; o &= 0xffff;
    int neg = o >> 15, zero = o == 0, pos = !neg && !zero, old = a2;
    int jump = ((I & 4) && neg) || ((I & 2) && zero) || ((I & 1) && pos);
    if (I & 8) r2[a2 & 32767] = o; if (I & 16) d2 = o; if (I & 32) a2 = o;
    p2 = jump ? old : (p2 + 1) & 0xffff;
}
int main(void) {
    long bad = 0; srand(1);
    for (int i = 0; i < 32768; i++) { rom[i] = (rand() & 1) ? (rand() & 0x7fff) : (0xe000 | (rand() & 0x1fff)); }
    for (int i = 0; i < 32768; i++) ram[i] = r2[i] = rand();
    for (long k = 0; k < 300000; k++) {
        PC &= 32767; p2 &= 32767; step(0); reference();
        if (A != a2 || D != d2 || (PC & 32767) != (p2 & 32767)) { bad++; break; }
    }
    bad += memcmp(ram, r2, sizeof ram) != 0;
    printf("30 万条随机指令，不一致 %ld\n", bad);
    return bad != 0;
}
