// Tiny i2c-dev helper for bring-up: i2cw BUS ADDR REG [VAL]
// Without VAL it reads the register and prints it.
#include <fcntl.h>
#include <linux/i2c-dev.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/ioctl.h>
#include <unistd.h>

int main(int argc, char **argv)
{
	char dev[32];
	unsigned char b[2];
	int fd;

	if (argc < 4)
		return 2;
	snprintf(dev, sizeof(dev), "/dev/i2c-%s", argv[1]);
	fd = open(dev, O_RDWR);
	if (fd < 0 || ioctl(fd, I2C_SLAVE, strtol(argv[2], NULL, 0)) < 0) {
		perror(dev);
		return 1;
	}
	b[0] = strtol(argv[3], NULL, 0);
	if (argc > 4) {
		b[1] = strtol(argv[4], NULL, 0);
		if (write(fd, b, 2) != 2) {
			perror("write");
			return 1;
		}
		return 0;
	}
	if (write(fd, b, 1) != 1 || read(fd, b + 1, 1) != 1) {
		perror("read");
		return 1;
	}
	printf("0x%02x\n", b[1]);
	return 0;
}
