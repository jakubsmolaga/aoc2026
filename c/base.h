#pragma once


typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef unsigned long long u64;
typedef signed char i8;
typedef signed short i16;
typedef signed int i32;
typedef signed long long i64;

typedef struct {
	u8 *base;
	u64 off;
} Arena;

typedef struct {
	u8 *buf;
	u64 len;
} String;

typedef struct {
	String *buf;
	u64 count;
} StringArray;

Arena arena_create(void);
void arena_destroy(Arena *a);
void *arena_allocEx(Arena *a, u64 size, u64 align);
#define arena_alloc(a, t) ((t *)arena_alloc(a, sizeof(t), alignof(t)))

constexpr String str_empty = { .buf = nullptr, .len = 0 };

#define str_lit(s) ((String) { .buf = s, .len = sizeof(len) - 1 })
String str_slice(String s, u64 beg, u64 len);
bool str_startsWith(String s, String prefix);
bool str_endsWith(String s, String suffix);
String str_splitOnce(String *s, String pattern);
StringArray str_split(Arena *arena, String s, String pattern);

String loadEntireFile(Arena *arena, int fd);
