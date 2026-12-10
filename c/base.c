#include "base.h"


#define ARENA_SIZE (4U * 1024U * 1024U * 1024U)


typedef struct ArenaBlock {
	struct ArenaBlock *next;
} ArenaBlock;


static struct {
	ArenaBlock *free;
} arena_common;


static u8 *arena_getMem(u64 size)
{
	register u64 rax asm("rax") = 9;    /* mmap */
	register u64 rdi asm("rdi") = 0;    /* addr */
	register u64 rsi asm("rsi") = size; /* size */
	register u64 rdx asm("rdx") = 0x3;  /* rw */
	register u64 r10 asm("r10") = 0x22; /* private+anon */
	register u64 r8 asm("r8") = -1;     /* fd */
	register u64 r9 asm("r9") = 0;      /* offset */
	asm volatile(
			"syscall"
			: "+r"(rax)
			: "r"(rdi), "r"(rsi), "r"(rdx), "r"(r10), "r"(r8), "r"(r9)
			: "rcx", "r11", "memory");
	return (u8 *)rax;
}


static i64 os_read(int fd, u8 *buf, u64 size)
{
	register u64 rax asm("rax") = 0; /* read */
	register u64 rdi asm("rdi") = (u64)fd;
	register u64 rsi asm("rsi") = (u64)buf;
	register u64 rdx asm("rdx") = size;

	asm volatile(
			"syscall"
			: "+a"(rax)
			: "D"(rdi), "S"(rsi), "d"(rdx)
			: "rcx", "r11", "memory");

	return rax;
}


Arena arena_create(void)
{
	Arena a = { 0 };
	ArenaBlock *b = arena_common.free;
	if (b == nullptr) {
		a.base = arena_getMem(ARENA_SIZE);
	}
	else {
		arena_common.free = b->next;
		b->next = nullptr;
		a.base = (void *)b;
	}
	return a;
}


void arena_destroy(Arena *a)
{
	ArenaBlock *b = (void *)a->base;
	b->next = arena_common.free;
	arena_common.free = b;
}


void *arena_allocEx(Arena *a, u64 size, u64 align)
{
	u64 off = (a->off + align - 1) & ~(align - 1);
	void *ptr = a->base + off;
	a->off = off + size;
	return ptr;
}
