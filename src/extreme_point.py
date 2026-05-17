# ============================================================
# Extreme Points Placement Strategy
# From Crainic, Perboli, Tadei (2008) — cited in IIT Madras paper
# ============================================================

def generate_extreme_points(uld):
    """
    Generate candidate (x,y,z) positions from corners of placed packages.
    Always includes (0,0,0). After each placement adds 3 new candidates.

    Timing: O(n) where n = packages placed. Typically < 1ms.
    """
    candidates = {(0.0, 0.0, 0.0)}
    for p in uld.packed_packages:
        lp, wp, hp = p.dims_in_orientation(p.orientation_idx)
        candidates.add((p.x + lp, p.y,       p.z      ))
        candidates.add((p.x,      p.y + wp,   p.z      ))
        candidates.add((p.x,      p.y,        p.z + hp ))
    # Prefer low z (ground), then low y, then low x
    return sorted(candidates, key=lambda pt: (pt[2], pt[1], pt[0]))

def find_first_valid_placement(uld, package):
    """
    Try all extreme points x all orientations.
    Returns (orientation_idx, x, y, z) or None.

    Timing: O(E * 6) per call. E grows with packages placed.
    """
    for (x, y, z) in generate_extreme_points(uld):
        for o_idx in range(len(package.orientations)):
            if check_placement_valid(uld, package, o_idx, x, y, z):
                return (o_idx, x, y, z)
    return None

def place_package(uld, package, orientation, x, y, z):
    """Commit placement — updates both ULD and Package state."""
    package.assigned_uld = uld.id
    package.orientation_idx = orientation
    package.x = x
    package.y = y
    package.z = z
    uld.packed_packages.append(package)
    uld.current_weight += package.weight

def remove_package(uld, package):
    """Undo a placement — used in backtracking and SA moves."""
    uld.packed_packages.remove(package)
    uld.current_weight -= package.weight
    package.reset()

print("Cell 4 loaded: Placement helpers ready")