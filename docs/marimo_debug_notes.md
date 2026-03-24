# Marimo Notebook Debug Notes
# combination_validator_demo.py — Investigation Log

*2026-03-24. Documents all attempts, findings, and open questions for future resolution.*

---

## Symptom

`marimo run analysis/combination_validator_demo.py` launches the server but renders only
the title/description cell. All cells that depend on `validate_combination`,
`validate_ingredient`, or `read_table` show nothing — no error, no spinner, just blank.

---

## Environment

| Item | Value |
|------|-------|
| Marimo installed | 0.18.4 |
| Platform | Windows 11 |
| Python | via uv venv |
| Working directory when running | `C:/Users/pon00/Projects/health-supplements` |
| Notebook path | `analysis/combination_validator_demo.py` |

---

## Attempts Chronology

### Attempt 1 — Original notebook (generated with 0.9.0 header)

**What was tried:** Notebook with `__generated_with = "0.9.0"` and setup cell using
`__file__` to build sys.path.

**Symptom:** Hourglass spinner, then nothing.

**Finding:** `__file__` is not available inside Marimo cell scope (cells are compiled as
synthetic modules with no `__file__` attribute). `sys.path.insert` silently added the
wrong path or raised `NameError`.

---

### Attempt 2 — Replace `__file__` with `mo.notebook_dir()`

**What was tried:**
```python
sys.path.insert(0, str(mo.notebook_dir().parent))
```

**Symptom:** Same — only title rendered.

**Finding (via `InternalApp(app).graph` introspection):** The setup cell had
`refs={'str'}`. Marimo's static AST walker detects the call `str(mo.notebook_dir().parent)`
and records `str` as a name reference — even though `str` is a Python builtin. Whether
this causes Marimo to mark the cell as having an unresolved dependency is unconfirmed,
but it is anomalous.

---

### Attempt 3 — Fix "refs only in return expression" bug

**What was tried:** Several cells had the pattern:
```python
def _(mo):
    return mo.md("...")   # mo only in return, not in body
```

Marimo 0.18.4's static analyzer does NOT track name references that appear only inside
the `return` expression. If `mo` is not used in the cell body (in an assignment or
statement), it does not appear in `cell.refs`, and Marimo does not inject it at runtime.

**Fix applied:** Changed every such cell to:
```python
def _(mo):
    _out = mo.md("...")   # mo now used in body → appears in refs
    return _out
```

**Result:** Graph `refs` looked correct for those cells. Title still rendered.
Scenario and coverage cells still did not render.

---

### Attempt 4 — Fix `return` inside `if/else` blocks

**What was tried:** Cells with:
```python
if condition:
    return value_a
else:
    return value_b
```

**Finding:** Marimo compiles cell bodies as module-level code (not inside a function).
`return` inside `if/else` blocks at module level raises `SyntaxError: return outside
function` at startup. The cell is silently dropped.

**Fix applied:** Changed to assign-then-return pattern:
```python
if condition:
    _x = value_a
else:
    _x = value_b
return _x
```

---

### Attempt 5 — Replace pandas Styler with `mo.Html()`

**What was tried:** Using `df.style.apply(...)` to color EXCEEDS_UPPER rows.

**Finding:** Pandas Styler objects do not render reliably inside `mo.vstack()` in
Marimo 0.18.4.

**Fix applied:** Replaced with hand-built HTML string passed to `mo.Html(...)`.

---

### Attempt 6 — Fix SFPL cell missing UI element refs

**What was tried:** The cell that displayed UI controls had:
```python
def _(mo, ingredient_input, qty_input, unit_input):
    _hdr = mo.md("...")
    return mo.vstack([_hdr, mo.hstack([ingredient_input, qty_input, unit_input])])
```

**Finding:** `ingredient_input`, `qty_input`, `unit_input` appeared only in the `return`
expression, so they were absent from `cell.refs`. Marimo's dependency graph did not know
this cell depended on the UI element cell, so it could execute before UI elements were
defined.

**Fix applied:** Used UI elements in the body:
```python
_controls = mo.hstack([ingredient_input, qty_input, unit_input])
return mo.vstack([_hdr, _controls])
```

---

### Attempt 7 — Full rewrite (5-cell minimal version)

**What was tried:** Complete rewrite with:
- 5 cells only
- All dependencies used in cell body (not just return or function signature)
- Removed `read_table` and pipeline stats (potential slow/crashing source)
- Inlined HTML table builder as nested function inside scenarios cell
- Interactive cell combines controls + result in one cell

**Graph verification output:**
```
Hbol: refs={'str'}  defs={'sys', 'validate_combination', 'mo', 'validate_ingredient'}
MJUe: refs={'mo'}   defs=set()
vblA: refs={'validate_combination', 'mo'}  defs=set()
bkHC: refs={'mo'}   defs={'ingredient_input', 'unit_input', 'qty_input'}
lEQa: refs={'unit_input', 'qty_input', 'ingredient_input', 'validate_ingredient', 'mo'}
```

**Runtime verification (outside Marimo):** All imports and function calls work correctly.

**Result:** Title still rendered. Scenario tables and interactive section still did not
render.

---

## Confirmed Technical Facts About Marimo 0.18.4

| Fact | Source |
|------|--------|
| `__file__` unavailable in cell scope | Marimo docs + runtime error |
| `mo.notebook_dir()` is the recommended replacement | Marimo docs |
| Refs in `return expr` only are NOT tracked | Confirmed via `InternalApp(app).graph` |
| `return` inside `if/else` at cell body level = SyntaxError | Confirmed via startup crash |
| Pandas Styler unreliable in `mo.vstack` | Confirmed by observation |
| Single-expression cells (`return expr` with no body) produce empty `code` and `refs` | Confirmed via graph introspection |
| `marimo check` CLI crashes on Windows with Korean text (UnicodeEncodeError) | Confirmed |

---

## Likely Root Cause (Unconfirmed)

**Hypothesis A: `mo.notebook_dir()` returns wrong path in `marimo run` context**

- When called outside the Marimo server, `mo.notebook_dir()` returns CWD
  (`C:/Users/pon00/Projects/health-supplements`)
- `.parent` then = `C:/Users/pon00/Projects` — wrong, `src/` is not there
- If the same happens inside the Marimo server, `from src.rules import ...` would raise
  `ModuleNotFoundError`, the setup cell silently fails, and every cell that needs
  `validate_combination` or `validate_ingredient` also fails — leaving only cells that
  need only `mo` (which Marimo may inject by default)
- This would explain exactly the observed symptom: title (needs only `mo`) renders;
  everything else (needs setup cell exports) does not

**Hypothesis B: `refs={'str'}` on setup cell causes dependency resolution failure**

- The setup cell's `str(...)` call is detected as a reference to `str`
- If Marimo tries to resolve `str` as a cell-defined symbol and fails, it may mark the
  setup cell as `STALE` or skip it
- Less likely since `str` is a builtin, but the anomaly is unexplained

**Hypothesis C: Silent exception in the setup cell swallowed by Marimo**

- An import error, path error, or parquet read error occurs in the setup cell at runtime
- Marimo 0.18.4 may suppress the error display in certain failure modes
- The cell produces no output and exports nothing

---

## Open Technical Questions to Research

1. **What does `mo.notebook_dir()` actually return inside `marimo run` on Windows?**
   Check Marimo 0.18.x source: `marimo/_runtime/context.py`. Does it use `__file__` of
   the notebook module or `os.getcwd()`? The behavior may differ between `marimo edit`
   and `marimo run`.

2. **Does `refs={'str'}` on a cell cause any special handling in the scheduler?**
   Check `marimo/_runtime/runner/` — specifically how the cell runner handles cells
   whose refs include names not defined in any other cell.

3. **Is there a way to see cell-level error output in `marimo run` mode?**
   The server might be swallowing exceptions that would be visible in `marimo edit`.
   Try `marimo edit` instead of `marimo run` to see cell error tracebacks.

4. **Does Marimo 0.18.4 inject `mo` as a global by default, independent of the setup cell?**
   If yes, this would confirm why cells needing only `mo` render while cells needing
   `validate_combination` do not — the setup cell is never executing.

5. **Is there a `--debug` or verbose flag for `marimo run` that logs cell execution errors?**
   Check `marimo run --help`.

6. **What is the recommended pattern for adding to `sys.path` in Marimo?**
   The Marimo docs recommend `mo.notebook_dir()` but may have a worked example with
   the exact `sys.path.insert` pattern. Check the Marimo cookbook/examples repo.

7. **Does Marimo treat nested-function name references differently from top-level ones?**
   The scenarios cell defines a `_render_table` function that calls `validate_combination`
   internally. Does Marimo's AST walker recurse into nested functions for ref detection?

---

## Fastest Next Action

Try `marimo edit analysis/combination_validator_demo.py` (not `run`) — the edit mode
shows cell error tracebacks in the UI, which would immediately reveal whether the setup
cell is raising an exception and what it is.

If an error appears in the setup cell, the likely fix is replacing:
```python
sys.path.insert(0, str(mo.notebook_dir().parent))
```
with a path computed at module level (outside cells) using `pathlib.Path(__file__).parent.parent`,
which IS available at module import time even if not in cell scope:
```python
import marimo
import pathlib as _pathlib
import sys as _sys
_sys.path.insert(0, str(_pathlib.Path(__file__).parent.parent))  # module level, __file__ works here

app = marimo.App(...)

@app.cell
def _():
    import marimo as mo
    from src.rules import validate_combination, validate_ingredient
    return mo, validate_combination, validate_ingredient
```

---

## Alternative Approaches If Marimo Remains Blocked

| Option | Effort | Notes |
|--------|--------|-------|
| Move `sys.path.insert` to module level (outside cells) | 5 min | `__file__` works at module level |
| Use `PYTHONPATH` env var: `PYTHONPATH=. marimo run ...` | 0 min | Sidesteps path issue entirely |
| Replace Marimo with a plain HTML file + embedded JS | 2 hours | Same approach as `ingredient_lookup.html` — no dependencies |
| Use Jupyter notebook | 30 min | Less reactive but well-understood |
| Use Streamlit | 1 hour | `streamlit run analysis/app.py` — mature, no dependency quirks |
