import math

# example
# seed = "abcde"
# res_start = 60 + 100000000000000 - 1
# res_len = 8

# data
seed = "bvkfpthd"
res_start = 1392 + 100000000000000 - 1
res_len = 16


def get_len_at_step(n: int):
    return (n**2 + n) // 2 + len(seed)


def get_step_from_idx(x: int):
    return int(((-1 + math.sqrt(1 + 8*(x - len(seed)))) // 2) + 1)


def get_original_char(x: int):
    while x >= len(seed):
        step = get_step_from_idx(x)
        total = get_len_at_step(step)
        off = total - x
        new_x = step - 1 + off - 1
        x = new_x
    return seed[x]

result = []
for i in range(res_start, res_start + res_len):
    result.append(get_original_char(i))

print("".join(result))
