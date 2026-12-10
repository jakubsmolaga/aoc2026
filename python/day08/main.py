import math
seed = "abcde"
res_start = 59
res_len = 8

original_seed = seed
def get_len_at_step(n: int):
    return (n**2 + n) // 2 + len(original_seed)
n = 0

def get_actual_len_at_step(n: int):
    s = "abcde"
    for i in range(n):
        s += s[i:i+i+1][::-1]
    return len(s)

def get_step_from_idx(x: int):
    return int(((-1 + math.sqrt(1 + 8*(x - len(original_seed)))) // 2) + 1)

step_origins = [0 for _ in range(len(seed))]

while len(seed[res_start:res_start+res_len]) != res_len:
    old_len = len(seed)
    chunk = seed[n:n+n+1][::-1]
    seed += chunk
    # print(len(seed), (((n + 1) * (n + 2)) // 2) + len(original_seed))
    # print(n, len(seed) , get_len_at_step(n + 1), get_actual_len_at_step(n + 1) )
    for i in range(old_len, len(seed)):
        print(n, get_step_from_idx(i))
    n += 1
    for c in chunk:
        step_origins.append(n)

# for i in range(0, 20):
#     print(i, get_len_at_step(i + 1), get_actual_len_at_step(i + 1))

line0 = "".join([str(i).ljust(3) for i in step_origins])
line1 = "".join([str(i).ljust(3) for i in range(0, len(seed))])
line2 = "".join([c.ljust(3) for c in list(seed)])
print(line0)
print(line1)
print(line2)
print(seed)
print(seed[res_start:res_start+res_len])
x = 60
print((-1 + math.sqrt(1 + 8*x)) // 2)
# n = (-1 + sqrt(1 + 8x)) / 2

def get_original_char(seed: str, x: int):
    while x >= len(seed):
        step = get_step_from_idx(x)
        total = get_len_at_step(step)
        off = total - x
        new_x = step - 1 + off - 1
        x = new_x
    return seed[x]

for i in range(res_start, res_start + res_len):
    c = get_original_char(original_seed, i)
    print(seed[i], c)


idxs = [0]
for i in range(1, len(seed)):
    if seed[i] == 'a':
        prev = idxs[-1]
        idxs.append(i)

# print(idxs)

def get_diffs(idxs: list[int]):
    diffs = []
    prev = 0
    for idx in idxs[1:]:
        diffs.append(idx - prev)
        prev = idx
    return diffs

diffs = get_diffs(idxs)

def check_loop(loop_len):
    for start in range(0, loop_len):
        current = None
        for i in range(start, len(diffs), loop_len):
            if current == None:
                current = diffs[i]
            if current != diffs[i]:
                return False
    return True



# print(diffs)
# print([int(x > 0) for x in get_diffs(diffs)])

for loop_len in range(1, len(diffs)):
    if check_loop(loop_len):
        print(loop_len)
