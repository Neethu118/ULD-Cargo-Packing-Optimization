# ============================================================
# Core Data Models
# Based on MILP formulation: Nafsa Saju, FedEx SMART Centre, IIT Madras, 2025
# ============================================================

from dataclasses import dataclass, field
from typing import Optional

def get_orientations(l, w, h):
    """All 6 axis-aligned orientations of a cuboid. Set O in MILP."""
    all_o = [(l,w,h),(l,h,w),(w,l,h),(w,h,l),(h,l,w),(h,w,l)]
    seen, unique = set(), []
    for o in all_o:
        if o not in seen:
            seen.add(o)
            unique.append(o)
    return unique

@dataclass
class Package:
    id: str
    length: float
    width: float
    height: float
    weight: float
    is_priority: bool
    cost: float = 0.0
    # Solved state
    assigned_uld: Optional[str] = field(default=None, repr=False)
    orientation_idx: Optional[int] = field(default=None, repr=False)
    x: Optional[float] = field(default=None, repr=False)
    y: Optional[float] = field(default=None, repr=False)
    z: Optional[float] = field(default=None, repr=False)

    def __post_init__(self):
        self._orientations = get_orientations(self.length, self.width, self.height)

    @property
    def orientations(self):
        return self._orientations

    def dims_in_orientation(self, o):
        return self._orientations[o]

    @property
    def is_packed(self):
        return self.assigned_uld is not None

    @property
    def volume(self):
        return self.length * self.width * self.height

    def reset(self):
        self.assigned_uld = None
        self.orientation_idx = None
        self.x = self.y = self.z = None

    def __hash__(self): return hash(self.id)
    def __eq__(self, other): return isinstance(other, Package) and self.id == other.id


@dataclass
class ULD:
    id: str
    length: float
    width: float
    height: float
    weight_limit: float
    packed_packages: list = field(default_factory=list, repr=False)
    current_weight: float = field(default=0.0, repr=False)

    @property
    def volume(self): return self.length * self.width * self.height

    @property
    def contains_priority(self):
        return any(p.is_priority for p in self.packed_packages)

    @property
    def remaining_weight(self): return self.weight_limit - self.current_weight

    @property
    def utilization(self):
        packed_vol = sum(p.volume for p in self.packed_packages)
        return packed_vol / self.volume if self.volume > 0 else 0.0

    def reset(self):
        self.packed_packages = []
        self.current_weight = 0.0

    def __hash__(self): return hash(self.id)
    def __eq__(self, other): return isinstance(other, ULD) and self.id == other.id


@dataclass
class PackingState:
    """
    Objective function (Option 2 — Fragmentation Penalty):
        Minimize  sum_{p in P} zp * costp  +  K * sum_{u in U} su
    """
    ulds: list
    packages: list
    K: float

    @property
    def unpacked_packages(self): return [p for p in self.packages if not p.is_packed]
    @property
    def packed_packages(self): return [p for p in self.packages if p.is_packed]
    @property
    def priority_packages(self): return [p for p in self.packages if p.is_priority]
    @property
    def economy_packages(self): return [p for p in self.packages if not p.is_priority]

    @property
    def delay_cost(self):                               # UNCHANGED
        return sum(p.cost for p in self.unpacked_packages if not p.is_priority)

    @property
    def priority_uld_cost(self):                        # UNCHANGED
        return self.K * sum(1 for u in self.ulds if u.contains_priority)

    @property
    def ulds_used(self):                                # NEW
        return sum(1 for u in self.ulds if u.packed_packages)


    @property
    def total_cost(self):                               # MODIFIED — added fragmentation_cost
        return self.delay_cost + self.priority_uld_cost

    @property
    def all_priority_packed(self):                      # UNCHANGED
        return all(p.is_packed for p in self.priority_packages)

    @property
    def volume_utilization(self):                       # UNCHANGED
        if not self.ulds: return 0.0
        return sum(u.utilization for u in self.ulds) / len(self.ulds)

    def summary(self):
        return {
            "total_cost": round(self.total_cost, 2),
            "delay_cost": round(self.delay_cost, 2),
            "priority_uld_cost": round(self.priority_uld_cost, 2),   # NEW
            "ulds_used": self.ulds_used,                                 # NEW
            "packages_packed": len(self.packed_packages),
            "packages_unpacked": len(self.unpacked_packages),
            "total_packages": len(self.packages),
            "priority_all_packed": self.all_priority_packed,
            "volume_utilization_pct": round(self.volume_utilization * 100, 2),
            "ulds_with_priority": sum(1 for u in self.ulds if u.contains_priority),
        }

    def reset(self):                                    # UNCHANGED
        for p in self.packages: p.reset()
        for u in self.ulds: u.reset()

