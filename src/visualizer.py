# ============================================================
# 3D Packing Visualization
#
# WHAT: Interactive 3D visualization of packing results using
#       Plotly. Shows all packed items as colored boxes inside
#       each ULD. Priority packages in red, economy in blue.
#
# WHERE: Run after any solver has produced a result.
# WHEN: Run to inspect any solver's packing visually.
#
# TIMING: < 5 seconds to render. Plotly renders in browser.
#
# USAGE:
#   visualize_packing(sa_result, title="SA Solution")
#   visualize_packing(csp_result, title="CSP Solution")
#   visualize_packing(rl_result_state, title="RL Solution")
# ============================================================

!pip install plotly --quiet

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np


def make_box_mesh(x, y, z, lx, ly, lz, color, opacity=0.6, name=""):
    """Create a 3D box mesh for a single package."""
    # 8 vertices of the box
    vertices_x = [x, x+lx, x+lx, x,   x, x+lx, x+lx, x  ]
    vertices_y = [y, y,    y+ly, y+ly, y, y,    y+ly, y+ly]
    vertices_z = [z, z,    z,    z,   z+lz,z+lz,z+lz,z+lz]

    # 12 triangles (2 per face, 6 faces)
    i = [0,0,0,0,4,4,0,0,1,1,2,2]
    j = [1,2,3,5,5,6,1,4,2,5,3,6]
    k = [2,3,1,4,6,7,4,5,5,2,6,3]  # corrected winding

    return go.Mesh3d(
        x=vertices_x, y=vertices_y, z=vertices_z,
        i=i, j=j, k=k,
        color=color,
        opacity=opacity,
        name=name,
        showlegend=False,
        hovertext=name,
        hoverinfo="text",
    )


def visualize_packing(packing_state, title="ULD Packing Solution", show_empty=True):
    """
    Render an interactive 3D visualization of a packing solution.

    Each ULD is shown as a separate subplot.
    Priority packages are red, economy are blue shades.
    The ULD boundary is shown as a wireframe.

    Args:
        packing_state : PackingState after solving
        title         : Plot title
        show_empty    : Show empty ULD boundaries too
    """
    n_ulds = len(packing_state.ulds)
    cols = min(3, n_ulds)
    rows = (n_ulds + cols - 1) // cols

    # Color palette for economy packages
    economy_colors = px.colors.qualitative.Set2

    fig = make_subplots(
        rows=rows, cols=cols,
        specs=[[{"type": "mesh3d"} for _ in range(cols)] for _ in range(rows)],
        subplot_titles=[f"{u.id} | {len(u.packed_packages)} pkgs | "
                        f"{u.utilization*100:.1f}% util"
                        for u in packing_state.ulds],
    )

    for uld_idx, uld in enumerate(packing_state.ulds):
        row = uld_idx // cols + 1
        col = uld_idx % cols + 1

        # ULD boundary wireframe
        L, W, H = uld.length, uld.width, uld.height
        edges_x = [0,L,L,0,0, None, 0,L,L,0,0, None, 0,0, None, L,L, None, L,L, None, 0,0]
        edges_y = [0,0,W,W,0, None, 0,0,W,W,0, None, 0,0, None, 0,0, None, W,W, None, W,W]
        edges_z = [0,0,0,0,0, None, H,H,H,H,H, None, 0,H, None, 0,H, None, 0,H, None, 0,H]

        fig.add_trace(go.Scatter3d(
            x=edges_x, y=edges_y, z=edges_z,
            mode='lines',
            line=dict(color='black', width=2),
            name=f"{uld.id} boundary",
            showlegend=False,
        ), row=row, col=col)

        # Packed packages
        economy_count = 0
        priority_shown = False
        economy_shown = False

        for pkg in uld.packed_packages:
            lp, wp, hp = pkg.dims_in_orientation(pkg.orientation_idx)
            color = 'red' if pkg.is_priority else economy_colors[economy_count % len(economy_colors)]
            if not pkg.is_priority:
                economy_count += 1

            show_in_legend = (pkg.is_priority and not priority_shown) or \
                             (not pkg.is_priority and not economy_shown)
            legend_name = "Priority" if pkg.is_priority else "Economy"
            if pkg.is_priority: priority_shown = True
            else: economy_shown = True

            box = make_box_mesh(
                pkg.x, pkg.y, pkg.z,
                lp, wp, hp,
                color=color,
                opacity=0.65,
                name=f"{pkg.id} ({'P' if pkg.is_priority else 'E'})",
            )
            fig.add_trace(box, row=row, col=col)

    fig.update_layout(
        title=dict(text=title, font=dict(size=18)),
        height=400 * rows,
        showlegend=False,
        paper_bgcolor='white',
    )

    # Update all 3D axes to show ULD bounds
    for uld_idx, uld in enumerate(packing_state.ulds):
        scene_key = f"scene{uld_idx+1}" if uld_idx > 0 else "scene"
        fig.update_layout(**{
            scene_key: dict(
                xaxis=dict(range=[0, uld.length], title="Length"),
                yaxis=dict(range=[0, uld.width],  title="Width"),
                zaxis=dict(range=[0, uld.height], title="Height"),
                aspectmode='manual',
                aspectratio=dict(
                    x=uld.length/300,
                    y=uld.width/300,
                    z=uld.height/300
                ),
            )
        })

    fig.show()
    print(f"\nVisualization: {title}")
    for uld in packing_state.ulds:
        print(f"  {uld.id}: {len(uld.packed_packages)} packages | "
              f"{uld.utilization*100:.1f}% volume | "
              f"{uld.current_weight:.1f}/{uld.weight_limit}kg")

#=========Usage==========
"""

# ---- Visualize PPO result (30 packages) ----
print("Rendering CSP visualization...")
visualize_packing(
    csp_result,
    title="CSP "
)


# ---- Visualize PPO result (30 packages) ----
print("Rendering DQN visualization...")
visualize_packing(
    ppo_result_state,
    title="DQN "
)


# ---- Visualize Hybrid CSP+PPO result ----
print("Rendering Hybrid CSP+DQN visualization...")
visualize_packing(
    csp_ppo_result_state,
    title="Hybrid CSP + DQN "
)
"""


# export per-ULD packing animations as GIFs
# Requires: pip install matplotlib imageio pillow --quiet

import io
import math
import numpy as np
import imageio.v3 as iio
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def _box_faces(x, y, z, lx, ly, lz):
    """Return the 6 faces of a box as lists of 4 vertices."""
    return [
        [[x,    y,    z   ], [x+lx, y,    z   ], [x+lx, y+ly, z   ], [x,    y+ly, z   ]],
        [[x,    y,    z+lz], [x+lx, y,    z+lz], [x+lx, y+ly, z+lz], [x,    y+ly, z+lz]],
        [[x,    y,    z   ], [x+lx, y,    z   ], [x+lx, y,    z+lz], [x,    y,    z+lz]],
        [[x,    y+ly, z   ], [x+lx, y+ly, z   ], [x+lx, y+ly, z+lz], [x,    y+ly, z+lz]],
        [[x,    y,    z   ], [x,    y+ly, z   ], [x,    y+ly, z+lz], [x,    y,    z+lz]],
        [[x+lx, y,    z   ], [x+lx, y+ly, z   ], [x+lx, y+ly, z+lz], [x+lx, y,    z+lz]],
    ]


def _draw_wireframe(ax, L, W, H):
    corners = np.array([
        [0,0,0],[L,0,0],[L,W,0],[0,W,0],
        [0,0,H],[L,0,H],[L,W,H],[0,W,H],
    ])
    for a, b in [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]:
        ax.plot(*zip(corners[a], corners[b]), color='#999', lw=0.8, alpha=0.6)


def _render_uld_frame(ax, uld, packages_so_far):
    """Draw a single ULD frame onto ax with the given subset of packages."""
    L, W, H = uld.length, uld.width, uld.height
    _draw_wireframe(ax, L, W, H)
    for pkg in packages_so_far:
        lp, wp, hp = pkg.dims_in_orientation(pkg.orientation_idx)
        color = '#e05252' if pkg.is_priority else '#4a90c4'
        poly = Poly3DCollection(_box_faces(pkg.x, pkg.y, pkg.z, lp, wp, hp),
                                alpha=0.65, linewidths=0.4)
        poly.set_facecolor(color)
        poly.set_edgecolor('#333333')
        ax.add_collection3d(poly)
    ax.set_xlim(0, L); ax.set_ylim(0, W); ax.set_zlim(0, H)
    ax.set_xlabel('L', fontsize=7, labelpad=1)
    ax.set_ylabel('W', fontsize=7, labelpad=1)
    ax.set_zlabel('H', fontsize=7, labelpad=1)
    ax.tick_params(labelsize=6)


def export_uld_gifs(
    packing_state,
    output_dir=".",
    fps=4,
    elev=25,
    azim=35,
    figsize=(6, 5),
    combined=True,
    combined_cols=3,
):
    """
    Export one animated GIF per ULD, plus an optional combined GIF.

    Each GIF shows packages being placed one at a time (sorted by z, y, x).
    Priority packages are red, economy are steelblue.

    Args:
        packing_state  : PackingState after solving
        output_dir     : Directory to write .gif files into
        fps            : Frames per second
        elev / azim    : Camera elevation and azimuth (degrees)
        figsize        : Figure size per ULD (inches) — used for per-ULD GIFs
        combined       : Also produce a side-by-side GIF of all ULDs together
        combined_cols  : Number of columns in the combined layout
    """
    import os
    os.makedirs(output_dir, exist_ok=True)

    ulds = packing_state.ulds
    n = len(ulds)

    # Sort each ULD's packages by (z, y, x) as a proxy for load order
    uld_ordered = {
        uld.id: sorted(uld.packed_packages, key=lambda p: (p.z, p.y, p.x))
        for uld in ulds
    }

    # Max steps across all ULDs — combined GIF must have equal-length frame lists
    max_steps = max((len(pkgs) for pkgs in uld_ordered.values()), default=0)
    if max_steps == 0:
        print("[export_uld_gifs] No packed packages found.")
        return

    # ── Per-ULD GIFs ──────────────────────────────────────────────────────────
    per_uld_frames = {}   # uld.id → list of PIL/numpy frames

    for uld in ulds:
        ordered = uld_ordered[uld.id]
        if not ordered:
            print(f"  Skipping {uld.id} — no packed packages.")
            per_uld_frames[uld.id] = []
            continue

        frames = []
        for i in range(1, len(ordered) + 1):
            fig = plt.figure(figsize=figsize, dpi=100)
            ax = fig.add_subplot(111, projection='3d')
            _render_uld_frame(ax, uld, ordered[:i])
            ax.view_init(elev=elev, azim=azim)
            util = uld.utilization * 100 if hasattr(uld, 'utilization') else 0
            ax.set_title(
                f"{uld.id}  —  {i}/{len(ordered)} pkgs  |  {util:.1f}% util",
                fontsize=9, pad=5
            )
            fig.tight_layout()
            buf = io.BytesIO()
            fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            plt.close(fig)
            buf.seek(0)
            frames.append(iio.imread(buf))

        per_uld_frames[uld.id] = frames
        out_path = os.path.join(output_dir, f"{uld.id}_packing.gif")
        iio.imwrite(out_path, frames, fps=fps, loop=0)
        print(f"  Saved: {out_path}  ({len(frames)} frames)")

    # ── Combined side-by-side GIF ─────────────────────────────────────────────
    if not combined:
        return

    cols = min(combined_cols, n)
    rows = math.ceil(n / cols)
    cell_w, cell_h = int(figsize[0] * 100), int(figsize[1] * 100)  # pixels per cell

    combined_frames = []
    for step in range(max_steps):
        fig, axes = plt.subplots(
            rows, cols,
            figsize=(figsize[0] * cols, figsize[1] * rows),
            subplot_kw={'projection': '3d'},
        )
        # Normalise axes to a flat list regardless of shape
        axes_flat = np.array(axes).flatten() if n > 1 else [axes]

        for idx, uld in enumerate(ulds):
            ax = axes_flat[idx]
            ordered = uld_ordered[uld.id]
            # Show packages up to min(step+1, len) so shorter ULDs hold their last frame
            visible = ordered[:min(step + 1, len(ordered))]
            _render_uld_frame(ax, uld, visible)
            ax.view_init(elev=elev, azim=azim)
            util = uld.utilization * 100 if hasattr(uld, 'utilization') else 0
            ax.set_title(
                f"{uld.id}\n{len(visible)}/{len(ordered)} pkgs | {util:.1f}%",
                fontsize=8, pad=3
            )

        # Hide any unused subplot slots
        for idx in range(n, len(axes_flat)):
            axes_flat[idx].set_visible(False)

        fig.suptitle(f"Packing sequence — step {step + 1}/{max_steps}", fontsize=10, y=1.01)
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        plt.close(fig)
        buf.seek(0)
        combined_frames.append(iio.imread(buf))

    combined_path = os.path.join(output_dir, "all_ulds_packing.gif")
    iio.imwrite(combined_path, combined_frames, fps=fps, loop=0)
    print(f"  Saved combined: {combined_path}  ({len(combined_frames)} frames)")



# ---- Usage ----
"""
export_uld_gifs(csp_result, output_dir="gifs/csp", fps=4, combined=True, combined_cols=min(3, len(csp_result.ulds)))
export_uld_gifs(ppo_result_state,  output_dir="gifs/dqn",  fps=4, combined=True, combined_cols=min(3, len(ppo_result_state.ulds)))
export_uld_gifs(csp_ppo_result_state,  output_dir="gifs/csp+dqn",  fps=4, combined=True, combined_cols=min(3, len(csp_ppo_result_state.ulds)))
"""
