from dataclasses import dataclass

lines = open('data.txt').read().strip().split('\n')

type Val = tuple[int, int]

@dataclass(frozen=True)
class EqNode:
    a: Node
    b: Node
    def __repr__(self):
        return f"{self.a} = {self.b}"

@dataclass(frozen=True)
class AddNode:
    a: Node
    b: Node
    def __repr__(self):
        return f"({self.a}+{self.b})"

@dataclass(frozen=True)
class ConstNode:
    val: Val
    def __repr__(self):
        x, y = self.val
        return f"({x},{y})"

@dataclass(frozen=True)
class DblNode:
    src: Node
    def __repr__(self):
        return f"(2*{self.src})"

@dataclass(frozen=True)
class HalfNode:
    src: Node
    def __repr__(self):
        return f"(2/{self.src})"

@dataclass(frozen=True)
class VarNode:
    name: str
    def __repr__(self) -> str:
        return self.name

@dataclass(frozen=True)
class NegNode:
    src: Node
    def __repr__(self):
        return f"(-{self.src})"

type Node = EqNode | AddNode | ConstNode | DblNode | HalfNode | VarNode | NegNode

nodes: dict[Node, Node] = {}
solutions: dict[str, Val] = {}
equations: set[EqNode] = set()

def intern(node: Node) -> Node:
    normalized = nodes.get(node)
    if normalized is not None:
        return normalized
    nodes[node] = node
    return node

def eq_node(a: Node, b: Node) -> Node:
    return intern(EqNode(a, b))

def add_node(a: Node, b: Node) -> Node:
    return intern(AddNode(a, b))

def const_node(val: Val) -> Node:
    return intern(ConstNode(val))

def dbl_node(src: Node) -> Node:
    return intern(DblNode(src))

def half_node(src: Node) -> Node:
    return intern(HalfNode(src))

def var_node(name: str) -> Node:
    return intern(VarNode(name))

def neg_node(src: Node) -> Node:
    return intern(NegNode(src))

for line in lines:
    target, rest = line.split(' is ')
    if rest.startswith('at '):
        x, y = [int(i) for i in rest.removeprefix('at ').split(',')]
        eq_node(var_node(target), const_node((x, y)))
    elif rest.startswith('between '):
        a, b = rest.removeprefix('between ').split(' and ')
        eq_node(var_node(target), half_node(add_node(var_node(a), var_node(b))))
        eq_node(var_node(a), add_node(dbl_node(var_node(target)), neg_node(var_node(b))))
        eq_node(var_node(b), add_node(dbl_node(var_node(target)), neg_node(var_node(a))))
    else:
        coord, src = rest.split(' from ')
        x, y = [int(i) for i in coord.split(',')]
        eq_node(var_node(target), add_node(var_node(src), const_node((x, y))))
        eq_node(var_node(src), add_node(var_node(target), const_node((-x, -y))))

print(len(solutions))

made_progress = False
aliases: dict[str, str] = {}

def resolve_alias(name: str):
    global aliases
    if name not in aliases:
        return name
    if aliases[name] == name:
        return name
    aliases[name] = resolve_alias(aliases[name])
    return aliases[name]

def cfold(node: Node) -> Node:
    global made_progress
    global aliases
    match node:
        case EqNode(VarNode(a), ConstNode(val)):
            solutions[a] = val
            made_progress = True
            return node
        case EqNode(ConstNode(val), VarNode(a)):
            solutions[a] = val
            made_progress = True
            return node
        case EqNode(ConstNode(a), ConstNode(b)):
            if a != b:
                raise Exception(f"How? {a}=/={b}")
            return node
        case EqNode(VarNode(a), VarNode(b)):
            if a in solutions and b in solutions:
                return node
            elif a in solutions:
                solutions[b] = solutions[a]
                made_progress = True
                return node
            elif b in solutions:
                solutions[a] = solutions[b]
                made_progress = True
                return node
            else:
                alias_a = resolve_alias(a)
                alias_b = resolve_alias(b)
                if alias_a != alias_b:
                    aliases[alias_a] = alias_b
                return node
        case EqNode(HalfNode(a), ConstNode(val)):
            made_progress = True
            return eq_node(const_node(val), half_node(cfold(a)))
        case EqNode(ConstNode(val), HalfNode(a)):
            x, y = val
            made_progress = True
            return eq_node(const_node((x * 2, y * 2)), cfold(a))
        case EqNode(ConstNode(val), AddNode(VarNode(name), ConstNode(val2))):
            x1, y1 = val
            x2, y2 = val2
            made_progress = True
            return eq_node(var_node(name), const_node((x1 - x2, y1 - y2)))
        case EqNode(a, AddNode(c, d)):
            eq_node(c, add_node(cfold(a), neg_node(cfold(d))))
            eq_node(d, add_node(cfold(a), neg_node(cfold(c))))
            return intern(node)
        case EqNode(AddNode(a, b), AddNode(c, d)):
            if a == c and b == d:
                return node
            if a == d and b == c:
                return node
            if a == c:
                made_progress = True
                return eq_node(cfold(b), cfold(d))
            if b == d:
                made_progress = True
                return eq_node(cfold(a), cfold(c))
            if a == c:
                made_progress = True
                return eq_node(cfold(b), cfold(d))
            if b == c:
                made_progress = True
                return eq_node(cfold(a), cfold(d))
            return intern(node)
        case EqNode(DblNode(a), DblNode(b)):
            made_progress = True
            return eq_node(cfold(a), cfold(b))
        case EqNode(HalfNode(a), HalfNode(b)):
            made_progress = True
            return eq_node(cfold(a), cfold(b))
        case EqNode(NegNode(a), NegNode(b)):
            made_progress = True
            return eq_node(cfold(a), cfold(b))
        case EqNode(a, b):
            return eq_node(cfold(a), cfold(b))
        case VarNode(name):
            if node.name in solutions:
                made_progress = True
                return const_node(solutions[name])
            alias = resolve_alias(name)
            return var_node(alias)
        case AddNode(ConstNode(a), ConstNode(b)):
            x1, y1 = a
            x2, y2 = b
            made_progress = True
            return const_node((x1 + x2, y1 + y2))
        case AddNode(ConstNode(val), a):
            return add_node(cfold(a), const_node(val))
        case AddNode(a, ConstNode(val)):
            if val == (0, 0):
                return cfold(a)
            else:
                return add_node(cfold(a), const_node(val))
        case AddNode(a, b):
            return add_node(cfold(a), cfold(b))
        case NegNode(ConstNode(a)):
            x, y = a
            made_progress = True
            return const_node((-x, -y))
        case NegNode(a):
            return neg_node(cfold(a))
        case DblNode(ConstNode(a)):
            x, y = a
            made_progress = True
            return const_node((2 * x, 2 * y))
        case DblNode(a):
            return dbl_node(cfold(a))
        case HalfNode(ConstNode(a)):
            x, y = a
            made_progress = True
            return const_node((x // 2, y // 2))
        case HalfNode(a):
            return half_node(cfold(a))
        case _:
            return intern(node)

for node in nodes:
    if isinstance(node, EqNode):
        print(node)
print()

def inline_singles(node: Node, defs: dict[str, Node]):
    global made_progress
    match node:
        case VarNode(name):
            if name in defs:
                made_progress = True
                return intern(defs[name])
            return intern(node)
        case AddNode(a, b):
            return add_node(inline_singles(a, defs), inline_singles(b, defs))
        case DblNode(a):
            return dbl_node(inline_singles(a, defs))
        case HalfNode(a):
            return half_node(inline_singles(a, defs))
        case NegNode(a):
            return neg_node(inline_singles(a, defs))
        case EqNode(a, b):
            return eq_node(inline_singles(a, defs), inline_singles(b, defs))
        case _:
            return intern(node)

def get_defs():
    defs: dict[str, set[Node]] = {}
    for node in nodes:
        match node:
            case EqNode(VarNode(name), expr):
                if name not in defs:
                    defs[name] = set()
                defs[name].add(expr)
    return defs


def pass_inline_singles():
    def_count: dict[str, int] = {}
    defs: dict[str, Node] = {}
    global nodes
    for node in nodes:
        match node:
            case EqNode(VarNode(_), VarNode(_)):
                pass
            case EqNode(VarNode(name), expr):
                if name not in def_count:
                    def_count[name] = 0
                def_count[name] += 1
                if def_count[name] == 1:
                    defs[name] = expr
                else:
                    defs.pop(name, None)
    if len(defs) == 0:
        return
    old_nodes = nodes
    nodes = {}
    for name in defs:
        intern(defs[name])
    for node in old_nodes:
        intern(inline_singles(node, defs))

def expand_defs():
    global nodes
    defs: dict[str, set[Node]] = {}
    for node in nodes:
        match node:
            case EqNode(VarNode(name), expr):
                if name not in defs:
                    defs[name] = set()
                defs[name].add(expr)
    for name in defs:
        exprs = list(defs[name])
        for i in range(len(exprs)):
            for j in range(i, len(exprs)):
                if exprs[i] != exprs[j]:
                    eq_node(exprs[i], exprs[j])

def print_defs():
    defs = get_defs()
    for name in defs:
        print(name, defs[name])

def integrate_aliases():
    global aliases
    global solutions
    for name in aliases:
        alias = resolve_alias(name)
        if name in solutions:
            solutions[alias] = solutions[name]
        if alias in solutions:
            solutions[name] = solutions[alias]

stall_counter = 0
while True:
    old_nodes = nodes
    nodes = {}
    made_progress = False
    for node in old_nodes:
        cfold(node)
    integrate_aliases()
    # pass_inline_singles()
    if len(solutions) == 397:
        print_defs()
        exit()
    if stall_counter > 100:
        break
    expand_defs()
    if not made_progress:
        stall_counter += 1
    if 'X' in solutions:
        print('X', solutions['X'])
        break
    # if len(solutions) == 397:
    #     print_defs()
    print(len(solutions), stall_counter, f"num_nodes={len(nodes)}")

defs = {}
for node in nodes:
    match node:
        case EqNode(VarNode(a), VarNode(b)):
            print("ALIAS", a, b)
        case EqNode(ConstNode(val), DblNode(a)):
            print("DOUBLE CONST", val, a)
        case EqNode(DblNode(a), ConstNode(val)):
            print("DOUBLE CONST", val, a)
        case EqNode(ConstNode(val), HalfNode(a)):
            print("HALF CONST", val, a)
        case EqNode(HalfNode(a), ConstNode(val)):
            print("HALF CONST", val, a)
    if isinstance(node, EqNode):
        if isinstance(node.a, VarNode):
            if node.a.name not in defs:
                defs[node.a.name] = set()
            defs[node.a.name].add(node.b)

for name in defs:
    print(name, defs[name])

if 'SHOVEL' in solutions:
    print('SHOVEL', solutions['SHOVEL'])
if 'X' in solutions:
    print('X', solutions['X'])

def is_node_related_to(node: Node, target: str) -> bool:
    match node:
        case VarNode(name):
            return name == target
        case AddNode(a, b):
            return is_node_related_to(a, target) or is_node_related_to(b, target)
        case EqNode(a, b):
            return is_node_related_to(a, target) or is_node_related_to(b, target)
        case DblNode(a):
            return is_node_related_to(a, target)
        case HalfNode(a):
            return is_node_related_to(a, target)
        case NegNode(a):
            return is_node_related_to(a, target)
        case _:
            return False

def children_of(node: Node) -> list[Node]:
    match node:
        case AddNode(a, b):
            return [a, b]
        case EqNode(a, b):
            return [a, b]
        case DblNode(a):
            return [a]
        case HalfNode(a):
            return [a]
        case NegNode(a):
            return [a]
        case _:
            return []


print()
print()
print()

interesting = set()
interesting.add(var_node('X'))
for i in range(5):
    for node in nodes:
        if node in interesting:
            for child in children_of(node):
                interesting.add(child)
        for child in children_of(node):
            if child in interesting:
                interesting.add(node)
for node in interesting:
    if isinstance(node, EqNode):
        print(node)

print(len(solutions))
