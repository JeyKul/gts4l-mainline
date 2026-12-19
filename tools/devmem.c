// devmem ADDR [COUNT] : read 32-bit words; devmem ADDR = VAL : write one word
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

int main(int argc, char **argv)
{
	unsigned long a, base;
	int n = 1, fd;
	volatile uint32_t *p;

	if (argc < 2)
		return 2;
	a = strtoul(argv[1], NULL, 0);
	if (argc > 2 && strcmp(argv[2], "="))
		n = strtol(argv[2], NULL, 0);
	fd = open("/dev/mem", O_RDWR | O_SYNC);
	if (fd < 0) {
		perror("/dev/mem");
		return 1;
	}
	base = a & ~0xfffUL;
	p = mmap(NULL, 0x2000 + n * 4, PROT_READ | PROT_WRITE, MAP_SHARED, fd, base);
	if (p == MAP_FAILED) {
		perror("mmap");
		return 1;
	}
	p += (a - base) / 4;
	if (argc > 3 && !strcmp(argv[2], "=")) {
		*p = strtoul(argv[3], NULL, 0);
		return 0;
	}
	for (int i = 0; i < n; i++)
		printf("0x%08lx: 0x%08x\n", a + i * 4, p[i]);
	return 0;
}
