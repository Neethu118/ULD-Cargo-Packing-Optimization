# ============================================================
# Data Loader — reads from a local input.txt file
#
# File format (same as original FedEx dataset):
#   Line 1: K (cost per priority ULD)
#   Line 2: number of ULDs
#   Next n lines: id,L,W,H,weight_limit
#   Next line: number of packages
#   Next m lines: id,L,W,H,weight,type,cost ('-' for priority)
#
# Usage:
#   state = load_from_file("input.txt")
#   state = load_from_file("/path/to/your/data.txt")
# ============================================================

def load_from_file(filepath: str) -> 'PackingState':
    """Load packing problem from a local .txt file."""
    with open(filepath, 'r') as f:
        return parse_input(f.read())

def parse_input(text: str) -> 'PackingState':
    """
    Parse the input.txt format used in the FedEx dataset.
    """
    lines = [l.strip() for l in text.strip().split('\n') if l.strip()]
    idx = 0

    # K — cost per priority ULD
    K = float(lines[idx]); idx += 1

    # ULDs
    n_ulds = int(lines[idx]); idx += 1
    ulds = []
    for _ in range(n_ulds):
        parts = lines[idx].split(','); idx += 1
        ulds.append(ULD(
            id=parts[0],
            length=float(parts[1]),
            width=float(parts[2]),
            height=float(parts[3]),
            weight_limit=float(parts[4]),
        ))

    # Packages
    n_packages = int(lines[idx]); idx += 1
    packages = []
    for _ in range(n_packages):
        parts = lines[idx].split(','); idx += 1
        is_priority = parts[5].strip().lower() == 'priority'
        cost = 0.0 if parts[6].strip() == '-' else float(parts[6].strip())
        packages.append(Package(
            id=parts[0],
            length=float(parts[1]),
            width=float(parts[2]),
            height=float(parts[3]),
            weight=float(parts[4]),
            is_priority=is_priority,
            cost=cost,
        ))

    state = PackingState(ulds=ulds, packages=packages, K=K)

    print(f"Dataset loaded from file:")
    print(f"  K = {K}")
    print(f"  ULDs: {len(ulds)}")
    for u in ulds:
        print(f"    {u.id}: {u.length}x{u.width}x{u.height}, limit={u.weight_limit}kg")
    print(f"  Packages: {len(packages)} total")
    priority_count = sum(1 for p in packages if p.is_priority)
    print(f"    Priority : {priority_count}")
    print(f"    Economy  : {len(packages) - priority_count}")

    return state


# ============================================================
# LOAD YOUR DATA — edit the path to point to your .txt file
# ============================================================
INPUT_FILE = "case2.txt"   # <-- change this path as needed

state = load_from_file(INPUT_FILE)
