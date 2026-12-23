// SPDX-License-Identifier: MIT
/*
 * Switch the first active CRTC off and back on with atomic modesets, so the
 * panel driver runs unprepare/prepare again. Usage: crtc-cycle [off-ms]
 * Build: gcc -O2 -o crtc-cycle crtc-cycle.c $(pkg-config --cflags --libs libdrm)
 */
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <xf86drm.h>
#include <xf86drmMode.h>

static uint32_t prop_id(int fd, uint32_t obj, uint32_t type, const char *name)
{
	drmModeObjectProperties *props = drmModeObjectGetProperties(fd, obj, type);
	uint32_t id = 0;

	for (uint32_t i = 0; props && i < props->count_props; i++) {
		drmModePropertyRes *p = drmModeGetProperty(fd, props->props[i]);

		if (p && !strcmp(p->name, name))
			id = p->prop_id;
		drmModeFreeProperty(p);
	}
	drmModeFreeObjectProperties(props);
	return id;
}

static int set_active(int fd, uint32_t crtc, uint32_t prop, int on)
{
	drmModeAtomicReq *req = drmModeAtomicAlloc();
	int ret;

	drmModeAtomicAddProperty(req, crtc, prop, on);
	ret = drmModeAtomicCommit(fd, req, DRM_MODE_ATOMIC_ALLOW_MODESET, NULL);
	drmModeAtomicFree(req);
	return ret;
}

int main(int argc, char **argv)
{
	int off_ms = argc > 1 ? atoi(argv[1]) : 500;
	drmModeRes *res;
	uint32_t crtc = 0, active;
	int fd = -1;

	for (int i = 0; i < 8 && !crtc; i++) {
		char path[32];

		snprintf(path, sizeof(path), "/dev/dri/card%d", i);
		fd = open(path, O_RDWR | O_CLOEXEC);
		if (fd < 0)
			continue;
		drmSetClientCap(fd, DRM_CLIENT_CAP_UNIVERSAL_PLANES, 1);
		if (drmSetClientCap(fd, DRM_CLIENT_CAP_ATOMIC, 1) || !(res = drmModeGetResources(fd))) {
			close(fd);
			continue;
		}
		for (int c = 0; c < res->count_crtcs && !crtc; c++) {
			drmModeCrtc *m = drmModeGetCrtc(fd, res->crtcs[c]);

			if (m && m->mode_valid)
				crtc = m->crtc_id;
			drmModeFreeCrtc(m);
		}
		drmModeFreeResources(res);
		if (!crtc)
			close(fd);
	}
	if (!crtc) {
		fprintf(stderr, "no active crtc\n");
		return 1;
	}
	active = prop_id(fd, crtc, DRM_MODE_OBJECT_CRTC, "ACTIVE");
	if (drmSetMaster(fd))
		perror("drmSetMaster");
	printf("crtc %u off: %d\n", crtc, set_active(fd, crtc, active, 0));
	usleep(off_ms * 1000);
	printf("crtc %u on: %d\n", crtc, set_active(fd, crtc, active, 1));
	return 0;
}
