// SPDX-License-Identifier: GPL-2.0-or-later
// A read-only geometry guard. This tool never grants permission to format data.
#define _POSIX_C_SOURCE 200809L
#define _FILE_OFFSET_BITS 64
#ifdef __APPLE__
#define _DARWIN_C_SOURCE 1
#endif
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#ifdef __linux__
#include <linux/fs.h>
#include <sys/ioctl.h>
#endif

enum { SECTOR = 512, ALIGNMENT = 2048 };
#define BOOT_START UINT64_C(32768)
#define BOOT_SECTORS_256_MIB (UINT64_C(256) * 2048)
#define BOOT_SECTORS_512_MIB (UINT64_C(512) * 2048)
#define STORAGE_SECTORS (UINT64_C(1024) * 2048)
#define MIN_GAMES_SECTORS (UINT64_C(256) * 2048)

static int fail(const char *message) {
    fprintf(stderr, "storage plan refused: %s\n", message);
    return 1;
}

static uint32_t le32(const unsigned char *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
           ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

static int read_exact(int fd, unsigned char *buffer, size_t length) {
    size_t done = 0;
    while (done < length) {
        ssize_t result = pread(fd, buffer + done, length - done, (off_t)done);
        if (result < 0 && errno == EINTR) continue;
        if (result <= 0) return 0;
        done += (size_t)result;
    }
    return 1;
}

// The factory marker is data, never shell code:
// RRGS1 <decimal MBR disk signature> <p1 start> <p1 count> <p2 start> <p2 count>
static int marker(const char *path, uint64_t values[5]) {
    int fd = open(path, O_RDONLY | O_NOFOLLOW | O_NONBLOCK);
    if (fd < 0) return 0;
    struct stat st;
    unsigned char buffer[256];
    int valid = fstat(fd, &st) == 0 && S_ISREG(st.st_mode) &&
                st.st_size > 0 && st.st_size < (off_t)sizeof(buffer) &&
                read_exact(fd, buffer, (size_t)st.st_size);
    close(fd);
    if (!valid || memchr(buffer, '\0', (size_t)st.st_size)) return 0;
    buffer[st.st_size] = '\0';
    char *save = NULL;
    char *token = strtok_r((char *)buffer, " \t\r\n", &save);
    if (!token || strcmp(token, "RRGS1")) return 0;
    for (size_t i = 0; i < 5; ++i) {
        token = strtok_r(NULL, " \t\r\n", &save);
        if (!token || !*token) return 0;
        for (const char *p = token; *p; ++p)
            if (*p < '0' || *p > '9') return 0;
        errno = 0;
        char *end = NULL;
        uintmax_t number = strtoumax(token, &end, 10);
        if (errno || *end || number > UINT32_MAX) return 0;
        values[i] = (uint64_t)number;
    }
    return strtok_r(NULL, " \t\r\n", &save) == NULL;
}

static int empty_entry(const unsigned char *p) {
    for (size_t i = 0; i < 16; ++i) if (p[i]) return 0;
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 4 || (strcmp(argv[1], "new") && strcmp(argv[1], "resume"))) {
        fprintf(stderr, "Usage: %s new|resume DISK FACTORY_MARKER\n", argv[0]);
        return 2;
    }
    uint64_t expected[5];
    if (!marker(argv[3], expected)) return fail("invalid factory marker");
    if (!expected[0] || expected[1] != BOOT_START ||
        (expected[2] != BOOT_SECTORS_256_MIB && expected[2] != BOOT_SECTORS_512_MIB) ||
        expected[3] != BOOT_START + expected[2] ||
        expected[4] != STORAGE_SECTORS)
        return fail("marker is not a supported RetroRunOS factory layout");

    int fd = open(argv[2], O_RDONLY | O_NOFOLLOW | O_NONBLOCK);
    if (fd < 0) return fail("cannot open disk read-only");
    struct stat st;
    uint64_t bytes = 0;
    int valid = fstat(fd, &st) == 0;
    if (valid && S_ISREG(st.st_mode) && st.st_size >= 0) bytes = (uint64_t)st.st_size;
#ifdef __linux__
    else if (valid && S_ISBLK(st.st_mode)) {
        int sector_size = 0;
        valid = ioctl(fd, BLKSSZGET, &sector_size) == 0 && sector_size == SECTOR &&
                ioctl(fd, BLKGETSIZE64, &bytes) == 0;
    }
#endif
    else valid = 0;
    unsigned char mbr[SECTOR];
    valid = valid && bytes % SECTOR == 0 && read_exact(fd, mbr, sizeof(mbr));
    close(fd);
    if (!valid) return fail("disk must be a readable 512-sector image or block device");
    uint64_t sectors = bytes / SECTOR;
    if (sectors > UINT32_MAX) return fail("capacity exceeds supported MBR range");
    if (mbr[510] != 0x55 || mbr[511] != 0xaa || le32(mbr + 440) != expected[0])
        return fail("MBR signature or disk identity mismatch");

    const unsigned char *p1 = mbr + 446, *p2 = p1 + 16, *p3 = p2 + 16, *p4 = p3 + 16;
    if (p1[0] != 0x80 || (p1[4] != 0x0b && p1[4] != 0x0c) || p2[0] || p2[4] != 0x83 ||
        le32(p1 + 8) != expected[1] || le32(p1 + 12) != expected[2] ||
        le32(p2 + 8) != expected[3] || le32(p2 + 12) != expected[4])
        return fail("boot/storage partition geometry or type mismatch");
    if (!empty_entry(p4)) return fail("unexpected fourth partition");

    uint64_t start = expected[3] + expected[4];
    // Keep at least one MiB unused at the end and align both boundaries.
    if (sectors < ALIGNMENT) return fail("card is too small");
    uint64_t end = ((sectors - ALIGNMENT) / ALIGNMENT) * ALIGNMENT;
    if (end < start || end - start < MIN_GAMES_SECTORS) return fail("insufficient GAMES capacity");
    uint64_t count = end - start;
    int present = !empty_entry(p3);
    if (present && !strcmp(argv[1], "new")) return fail("third partition already exists");
    if (present && (p3[0] || p3[4] != 0x07 || le32(p3 + 8) != start || le32(p3 + 12) != count))
        return fail("existing third partition does not match the plan");
    printf("RRGS1 %" PRIu64 " %" PRIu64 " %s\n", start, count, present ? "present" : "absent");
    return 0;
}
