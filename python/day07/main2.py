import sys
import z3

path = sys.argv[1] if len(sys.argv) > 1 else 'data.txt'
target_name = sys.argv[2] if len(sys.argv) > 2 else 'X'

lines = [l.strip() for l in open(path).read().splitlines() if l.strip()]

# Reals, not Ints: "between" can legitimately give a half-integer intermediate
# point, and with Ints that would make the whole system "unsat".
def point(name):
    return z3.Real(f"{name}.x"), z3.Real(f"{name}.y")

s = z3.Solver()
for line in lines:
    target, rest = line.split(' is ')
    tx, ty = point(target)
    if rest.startswith('at '):
        x, y = [int(i) for i in rest.removeprefix('at ').split(',')]
        s.add(tx == x, ty == y)
    elif rest.startswith('between '):
        a, b = rest.removeprefix('between ').split(' and ')
        (ax, ay), (bx, by) = point(a), point(b)
        s.add(2 * tx == ax + bx, 2 * ty == ay + by)
    else:
        coord, src = rest.split(' from ')
        x, y = [int(i) for i in coord.split(',')]
        sx, sy = point(src)
        s.add(tx == sx + x, ty == sy + y)

if s.check() != z3.sat:
    print("No solution exists (the data is contradictory).")
    sys.exit(1)

m = s.model()
X, Y = point(target_name)
vx, vy = m.eval(X, model_completion=True), m.eval(Y, model_completion=True)

# Most points aren't pinned down, so z3 just picks arbitrary values for them.
# Check that no other model gives the target a different position.
s.add(z3.Or(X != vx, Y != vy))
unique = s.check() == z3.unsat

print(target_name, (vx, vy))
if not unique:
    print(f"WARNING: {target_name} is not uniquely determined; this is just one possible value.")
