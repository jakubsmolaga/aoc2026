lines = open("data.txt").read().strip().split('\n')
g = {}
for line in lines:
    start, rest = line.split('-')
    others = rest.split(',')
    for other in others:
        if start not in g:
            g[start] = []
        g[start].append(other)
        if other not in g:
            g[other] = []
        g[other].append(start)

nodes_per_coord: dict[tuple[int, int], str] = {}
coords: dict[str, tuple[int, int]] = {}

corners = 0
sides = 0
for node in g:
    if len(g[node]) == 2:
        corners += 1
    elif len(g[node]) == 3:
        sides += 1

w = (sides // 4) + 2
h = w

def place_node(node: str, coord: tuple[int, int]):
    coords[node] = coord
    nodes_per_coord[coord] = node
    print(len(coords), '/', w * h)

def neighbors_of(x: int, y: int) -> list[tuple[int, int]]:
    tmp = [(x - 1, y), (x, y - 1), (x + 1, y), (x, y + 1)]
    return [(x, y) for (x, y) in tmp if (x >= 0 and y >= 0 and x < w and y < h)]

def empty_neighbors_of(x: int, y: int):
    return [pos for pos in neighbors_of(x, y) if pos not in nodes_per_coord]

def is_rim_pos(pos: tuple[int, int]):
    x, y = pos
    return (x == 0) or (y == 0) or (x == w - 1) or (y == h - 1)

def is_corner_pos(pos: tuple[int, int]):
    return pos in [(0, 0), (w-1, 0), (w-1, h-1), (0, h-1)]

def find_node_placement(node: str) -> tuple[int, int] | None:
    # if node == "1":
    #     return (47, 30)
    # if node == "2":
    #     return (29, 59)
    # if node == "3":
    #     return (56, 35)
    if node in coords:
        return coords[node]
    options = set()
    for n in g[node]:
        if n not in coords:
            continue
        x, y = coords[n]
        cur_options = set(empty_neighbors_of(x, y))
        if len(options) == 0:
            options = set(cur_options)
        else:
            options = options.intersection(cur_options)
    if len(g[node]) == 2:
        options = set(pos for pos in options if is_corner_pos(pos))
    elif len(g[node]) == 3:
        options = set(pos for pos in options if is_rim_pos(pos))
    if len(options) == 1:
        return options.pop()
    return None

def explore(start: str):
    if start not in coords:
        pos = find_node_placement(start)
        if pos != None:
            place_node(start, pos)
    if start in coords:
        for node in g[start]:
            if node not in coords:
                explore(node)

for start in g:
    if len(g[start]) == 2:
        # place_node(start, (0, 0))
        # place_node(g[start][0], (1, 0))
        # place_node(g[start][1], (0, 1))
        place_node(start, (w-1, h-1))
        place_node(g[start][1], (w-2, h-1))
        place_node(g[start][0], (w-1, h-2))
        break

todos = [node for node in g]
next_todos = []
while len(todos) > 0 or len(next_todos) > 0:
    while len(next_todos) > 0:
        todos.append(next_todos.pop())
    made_progress = False
    while len(todos) > 0:
        node = todos.pop()
        # explore(node)
        if node not in coords:
            pos = find_node_placement(node)
            if pos != None:
                place_node(node, pos)
        if node not in coords:
            next_todos.append(node)
        else:
            made_progress = True
    if not made_progress:
        break

for y in range(0, h):
    line = ""
    for x in range(0, w):
        if (x, y) not in nodes_per_coord:
            line += "     "
        else:
            node = nodes_per_coord[(x, y)]
            if node in g["1"] or node in g["2"] or node in g["3"]:
                line += f"\033[31m{node.ljust(5)}\033[0m"
            else:
                line += node.ljust(5)
    print(line)

print(len(todos) + len(next_todos))
for node in ["1", "2", "3"]:
    x, y = coords[node]
    print(g[node], (x + 20, y + 26))
    for other in ["1", "2", "3"]:
        if node == other:
            continue

x, y = coords["2026"]
print(f"{x + 20},{y + 26}")
# print(nodes_per_coord[(w//2, h//2)])
