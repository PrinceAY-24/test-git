import trap_state as trap_state
from trap_state import counter, items, bump

bump()
items.append("x")

print("from-imported counter:", counter)
print("module attribute:", trap_state.counter)
print("from-imported list:", items)