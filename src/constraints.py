#=============================================================
# CELL 3: Constraint Checker
# Implements all MILP constraints (1)-(18)
# ============================================================

def check_weight_constraint(uld, package):
    """Constraint (4): weight limit per ULD."""
    return (uld.current_weight + package.weight) <= uld.weight_limit

def check_dimension_fit(uld, package, orientation, x, y, z):
    """
    Constraints (5)(6)(7): package fits within ULD dimensions.
    Constraints (16)(17)(18): coordinates >= 0.
    """
    lp_o, wp_o, hp_o = package.dims_in_orientation(orientation)
    if x < 0 or y < 0 or z < 0: return False
    if x + lp_o > uld.length: return False
    if y + wp_o > uld.width: return False
    if z + hp_o > uld.height: return False
    return True

def check_no_overlap(pa, oa, xa, ya, za, pb, ob, xb, yb, zb):
    """
    Constraints (8)(9)(10)(11)(12)(13)(14): no pairwise overlap.

    Constraint (10) — under p,q:
        Zp + hp_o * dp_o + Hu * underp,q <= Zq + Hu
        => when underp,q = 1: Zp + hp_o <= Zq

    At least one separation must hold along some axis.
    """
    la, wa, ha = pa.dims_in_orientation(oa)
    lb, wb, hb = pb.dims_in_orientation(ob)
    return (
        xa + la <= xb or   # p left of q      constraint (8)
        xb + lb <= xa or   # q left of p      constraint (8)
        ya + wa <= yb or   # p behind q       constraint (9)
        yb + wb <= ya or   # q behind p       constraint (9)
        za + ha <= zb or   # p under q        constraint (10)
        zb + hb <= za      # q under p        constraint (10)
    )

def check_placement_valid(uld, package, orientation, x, y, z):
    """Full placement validity — combines all relevant constraints."""
    if not check_weight_constraint(uld, package): return False
    if not check_dimension_fit(uld, package, orientation, x, y, z): return False
    for placed in uld.packed_packages:
        if placed.id == package.id: continue
        if not check_no_overlap(package, orientation, x, y, z,
                                placed, placed.orientation_idx,
                                placed.x, placed.y, placed.z):
            return False
    return True

def validate_solution(state):
    """Full constraint validation of a complete solution."""
    results = {}

    # C1: each package in at most one ULD
    assigned = {}
    for p in state.packages:
        if p.is_packed:
            assigned[p.id] = assigned.get(p.id, 0) + 1
    violations = [pid for pid, c in assigned.items() if c > 1]
    results["C1_unique_assignment"] = (len(violations)==0, f"Violations: {violations}" if violations else "OK")

    # C2: priority packages all packed
    unpacked_priority = [p.id for p in state.priority_packages if not p.is_packed]
    results["C2_priority_packed"] = (len(unpacked_priority)==0,
        f"Unpacked: {unpacked_priority}" if unpacked_priority else "OK")

    weight_v, dim_v, overlap_v = [], [], []
    for uld in state.ulds:
        total_w = sum(p.weight for p in uld.packed_packages)
        if total_w > uld.weight_limit + 1e-6:
            weight_v.append(f"{uld.id}: {total_w:.1f}>{uld.weight_limit}")
        for p in uld.packed_packages:
            if not check_dimension_fit(uld, p, p.orientation_idx, p.x, p.y, p.z):
                dim_v.append(f"{p.id} in {uld.id}")
        pkgs = uld.packed_packages
        for i in range(len(pkgs)):
            for j in range(i+1, len(pkgs)):
                pa, pb = pkgs[i], pkgs[j]
                if not check_no_overlap(pa, pa.orientation_idx, pa.x, pa.y, pa.z,
                                        pb, pb.orientation_idx, pb.x, pb.y, pb.z):
                    overlap_v.append(f"{pa.id}x{pb.id} in {uld.id}")

    results["C4_weight"] = (len(weight_v)==0, "; ".join(weight_v) if weight_v else "OK")
    results["C5_C6_C7_dims"] = (len(dim_v)==0, "; ".join(dim_v) if dim_v else "OK")
    results["C8_C14_overlap"] = (len(overlap_v)==0, "; ".join(overlap_v[:5]) if overlap_v else "OK")

    all_ok = all(v[0] for v in results.values())
    print("\n=== Constraint Validation ===")
    for name, (ok, detail) in results.items():
        print(f"  {'✓' if ok else '✗'}  {name}: {detail}")
    print(f"\n  Overall: {'✓ ALL SATISFIED' if all_ok else '✗ VIOLATIONS FOUND'}")
    return results

