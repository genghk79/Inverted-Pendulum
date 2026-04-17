## Context

`animate()` in `animation.py` already receives parallel arrays (`cart_pos`, `pend_theta`, `ctrl_sig`, `time`) and uses frame index `i` to pick the current value in `update()`. Adding mode is a straightforward extension of this pattern. The mode list is produced in `main.py`'s simulation loop, where `mode` is already tracked as a string variable.

## Goals / Non-Goals

**Goals:**
- Display current controller mode as a text label on the animation panel, updated each frame
- Colour-code the label for instant readability (orange = swing-up, green = stabilise)
- Keep `animate()` backward-compatible — `ctrl_mode` defaults to `None` so callers without swing-up still work

**Non-Goals:**
- Modifying the time-series plots to shade swing-up vs stabilise regions
- Any UI beyond the text label (buttons, overlays, legend entries)

## Decisions

### D1: Pass full mode list, not a switch timestamp
**Decision**: Pass `ctrl_mode: list[str] | None` parallel to other arrays; index it at `frame_indices[frame_idx]` in `update()`.

**Rationale**: Consistent with how all other data is passed. Allows future extensions (e.g., shading regions). A scalar switch-time would require logic to decide which label to show per frame — that logic belongs in the caller, not the display.

---

### D2: Text artist on animation panel, top-left corner
**Decision**: Use `ax_anim.text(0.02, 0.95, ..., transform=ax_anim.transAxes)` — axes-relative coordinates so position is independent of data range.

**Rationale**: Axes-relative placement is robust to different viewport sizes and cart travel ranges. Top-left keeps it away from the pendulum action which is typically centred.

---

### D3: Colour-coding — orange for swing-up, green for stabilise
**Decision**: `'swing_up'` → `'darkorange'`, `'stabilise'` → `'forestgreen'`.

**Rationale**: Orange suggests active/dynamic motion; green suggests stable equilibrium. Both are distinct from the existing plot colours (blue, orange tab, green tab are used in plots — using named colours avoids clash).

## Risks / Trade-offs

- **blit=True and text**: `Text` artists can be tricky with `blit=True` — they must be included in the return tuple of `update()` to be redrawn. Adding `mode_label` to the return tuple handles this.
- **`ctrl_mode=None` fallback**: When `None`, the text object is created but hidden (`visible=False`) and never updated — no cost at runtime.
