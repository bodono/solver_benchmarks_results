"""Solver-neutral figures for the results repository's front page: the build's mkfig.py, run from its own file,
plus one hook that removes every privilege the SCS documentation's figures give SCS.

    mkfig_readme.py OUT_DIR fam=FIGIN_DIR ... [make_figures options] (--docs-labels | --build-labels) --neutral \
        [--series-as BASE=SOLVER ...] [--series-label BASE=LABEL ...] [--cpo3-colour HEX]

--build-labels (instead of --docs-labels; removed from argv before mkfig runs): mkfig's labels outside the docs set
("SCS 3.4.0 (CPU, MKL Pardiso)", "PIQP default", ...), for the folder's figures/all, cpu and lp354, drawn by
tools/build_cpo3.py with the same hook. --series-label BASE=LABEL (repeatable; removed from argv): after step 1, the
label of a series drawn as another solver (it keeps that solver's colour), e.g. "cpo3, inf tol 1e-4", as mkfig labels
PIQP's certificate runs outside the docs set.

What it runs. The build's wrapper (archive build_tools/mkfig.py, sha256 pinned below) is compiled from its own file
and executed, so its checks (each fam=DIR must hold a figin.json naming that family), its labels (--docs-labels:
"SCS (CPU, MKL Pardiso)", "PIQP", "CVXOPT", "cuOpt PDLP (GPU)", ...) and its colours all apply as in the build.
make_figures.py is the one mkfig.py loads and pins (harness a3343b36). Nothing in either file is changed. The hook
runs just before mkfig's final `mf.main()`.

What the hook does (all of it; step 4 runs first, so that step 1 lends cpo3's colour to its other series):
1. --series-as BASE=SOLVER (repeatable; removed from argv before mkfig runs): series BASE is drawn with SOLVER's
   label and colour. Used for cpo3's certificate series (cpo3_inf4, cpo3_inf6 -> cpo3), as mkfig does for
   piqp_dflt_inf6 / piqp_dflt_inf8 -> PIQP. BASE must not already have a label or colour of its own.
2. Requires make_figures' --neutral on the command line. In make_figures a3343b36, --neutral already: draws every
   profile line solid at width 2.0 (style_for), colours every bar with its solver's colour, edge included
   (bar_style, NEUTRAL_COLORS is the SOLVER_COLORS dict itself), and makes no y label bold (bar_style's is_scs is
   False under NEUTRAL). This is how the repository drew its solver-neutral figures before (scs33_2026-09 and
   scs332_2026-11: `make_figures.py --neutral`).
3. Empties make_figures' SCS_STYLE, after mkfig has copied the SCS colours from it into SOLVER_COLORS. --neutral
   leaves one SCS privilege in draw_profile: SCS lines drawn after every other line at zorder 3. With SCS_STYLE
   empty, every line has zorder 2 and lines (and legend entries) come in the profile's column order, which is the
   solver ids sorted (pandas pivot). Nothing else reads SCS_STYLE once --neutral is set.
4. cpo3's colour (CPO3_COLOUR below; --cpo3-colour HEX overrides it for one call). By default it is make_figures'
   own, #637939 (dark olive): cpo3's colour in make_figures' palette, used in every figure this wrapper draws (the
   folder's figures/readme, and figures/all, cpu and lp354, which tools/build_cpo3.py draws through it with
   --build-labels), and the colour the repository's earlier neutral figures (scs33_2026-09) gave qpo3, next to
   cuOpt's green #2ca02c as here.
   Then this step changes nothing. Another colour can be set: one no solver has in make_figures, or one in
   BORROWABLE, whose owner these figures must exclude (orange #ff7f0e, QTQP on the GPU's; the hook refuses unless
   qtqp_cudss is excluded). Every other colour is make_figures' (and mkfig's mapping of the build's ids).
5. Checks the palette: every solver the README figures can show has the fixed colour COLOURS gives it, and no two
   different solvers share a colour. The variants of one solver (PIQP's three runs; cuOpt's two forced methods, which
   never share a figure; cpo3's three certificate series) share their solver's colour.
"""
import hashlib
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
MKFIG = Path.home() / "scs33_tools" / "profiles_340f" / "mkfig.py"     # the build's (archive: build_tools/mkfig.py)
MKFIG_SHA256 = "f6a598f10b87a14b1ea5c311e9e103e106d23447e8333559861d64a309a87432"

# cpo3's colour, set here only. MF_CPO3 is make_figures a3343b36's own (dark olive), the default: cpo3's line colour
# in make_figures. "#ff7f0e" (orange, BORROWABLE) is the one alternative this wrapper allows.
MF_CPO3 = "#637939"
CPO3_COLOUR = MF_CPO3
# Colours of make_figures' palette cpo3 may take instead, with the solver that has them there (it must be excluded).
BORROWABLE = {"#ff7f0e": "qtqp_cudss"}

# The fixed colour of every solver in these figures (one per solver, the same in every figure). These are
# make_figures a3343b36's SOLVER_COLORS, with the build's series ids mapped as mkfig.py maps them, and cpo3's
# CPO3_COLOUR (step 4 above); the hook checks that the colours in force are these.
SOLVER_OF = {"scs333_cpu": "SCS CPU", "scs333_cudss": "SCS GPU", "clarabel": "Clarabel", "piqp_dflt": "PIQP",
             "piqp_dflt_inf6": "PIQP", "piqp_dflt_inf8": "PIQP", "osqp": "OSQP", "proxqp": "ProxQP",
             "highs": "HiGHS", "pdlp": "PDLP", "cuopt_pdlp": "cuOpt", "cuopt_barrier": "cuOpt",
             "cvxopt_dflt": "CVXOPT", "sdpa": "SDPA", "cpo3": "cpo3"}
COLOURS = {"SCS CPU": "#1f77b4", "SCS GPU": "#d62728", "Clarabel": "#7f7f7f", "PIQP": "#e377c2", "OSQP": "#8c564b",
           "ProxQP": "#bcbd22", "HiGHS": "#9467bd", "PDLP": "#17becf", "cuOpt": "#2ca02c", "CVXOPT": "#8c6d31",
           "SDPA": "#a55194", "cpo3": CPO3_COLOUR}


def die(msg: str) -> None:
    sys.exit(f"mkfig_readme: {msg}")


# --series-as BASE=SOLVER, removed before mkfig and make_figures see argv
series_as: dict = {}
series_label: dict = {}
build_labels = False
argv = []
i = 1
while i < len(sys.argv):
    a = sys.argv[i]
    if a == "--series-as":
        if i + 1 >= len(sys.argv) or "=" not in sys.argv[i + 1]:
            die("--series-as needs BASE=SOLVER")
        base, solver = sys.argv[i + 1].split("=", 1)
        series_as[base] = solver
        i += 2
        continue
    if a == "--series-label":
        if i + 1 >= len(sys.argv) or "=" not in sys.argv[i + 1]:
            die("--series-label needs BASE=LABEL")
        base, label = sys.argv[i + 1].split("=", 1)
        series_label[base] = label
        i += 2
        continue
    if a == "--build-labels":
        build_labels = True
        i += 1
        continue
    if a == "--cpo3-colour":
        if i + 1 >= len(sys.argv) or not re.fullmatch(r"#[0-9a-f]{6}", sys.argv[i + 1]):
            die("--cpo3-colour needs a colour #rrggbb (lower case)")
        CPO3_COLOUR = sys.argv[i + 1]
        i += 2
        continue
    argv.append(a)
    i += 1
sys.argv[1:] = argv
CPO3_COLOUR = CPO3_COLOUR.lower()
COLOURS["cpo3"] = CPO3_COLOUR
if "--neutral" not in sys.argv:
    die("the README figures are solver-neutral: pass --neutral")
if ("--docs-labels" in sys.argv) == build_labels:
    die("pass exactly one of --docs-labels (the README figures) and --build-labels (figures/all, cpu, lp354)")
if set(series_label) - set(series_as):
    die(f"--series-label for a series not drawn as another solver: {sorted(set(series_label) - set(series_as))}")

src = MKFIG.read_bytes()
if hashlib.sha256(src).hexdigest() != MKFIG_SHA256:
    die(f"{MKFIG} is not the build's mkfig.py (sha256 {MKFIG_SHA256})")
text = src.decode()
head, sep, tail = text.rpartition("mf.main()")
if not sep or tail.strip():
    die("mkfig.py does not end with mf.main()")


def readme_hook(mf) -> None:
    # 4 (first, so that step 1 lends cpo3's colour to its other series). cpo3's colour
    if mf.SOLVER_COLORS.get("cpo3") != MF_CPO3:
        die(f"make_figures does not give cpo3 {MF_CPO3}")
    if CPO3_COLOUR == MF_CPO3:
        print(f"mkfig_readme: cpo3 drawn in make_figures' colour {MF_CPO3}")
    else:
        owners = sorted(b for b, c in mf.SOLVER_COLORS.items() if b != "cpo3" and c.lower() == CPO3_COLOUR)
        owner = BORROWABLE.get(CPO3_COLOUR)
        if owners and owners != [owner]:
            die(f"cpo3's colour {CPO3_COLOUR} belongs to {owners} in make_figures (allowed: BORROWABLE)")
        if owner is not None:
            excluded = {sys.argv[j + 1] for j, a in enumerate(sys.argv[:-1]) if a == "--exclude-solver"}
            if mf.SOLVER_COLORS.get(owner) != CPO3_COLOUR:
                die(f"make_figures does not give {owner} {CPO3_COLOUR}")
            if owner not in excluded:
                die(f"cpo3 takes {owner}'s colour {CPO3_COLOUR}: {owner} must be excluded (--exclude-solver {owner})")
        mf.SOLVER_COLORS["cpo3"] = CPO3_COLOUR
        print(f"mkfig_readme: cpo3 drawn in {CPO3_COLOUR} (make_figures: {MF_CPO3})"
              + (f"; {CPO3_COLOUR} is {owner}'s, excluded here" if owner else ""))
    # 1. series drawn as another solver
    for base, solver in sorted(series_as.items()):
        if base in mf.SOLVER_LABELS or base in mf.SOLVER_COLORS:
            die(f"{base} already has a label or colour of its own")
        if solver not in mf.SOLVER_LABELS or solver not in mf.SOLVER_COLORS:
            die(f"{solver} has no label or colour to lend {base}")
        mf.SOLVER_LABELS[base] = mf.SOLVER_LABELS[solver]
        mf.SOLVER_COLORS[base] = mf.SOLVER_COLORS[solver]
        SOLVER_OF[base] = SOLVER_OF.get(solver, solver)
        if base in series_label:
            mf.SOLVER_LABELS[base] = series_label[base]
        print(f"mkfig_readme: {base} drawn as {solver}: label {mf.SOLVER_LABELS[base]!r}, "
              f"colour {mf.SOLVER_COLORS[base]}")
    # 2. make_figures' neutral mode (set by main() from --neutral, checked above); NEUTRAL_COLORS is SOLVER_COLORS
    if mf.NEUTRAL_COLORS is not mf.SOLVER_COLORS:
        die("make_figures' NEUTRAL_COLORS is not its SOLVER_COLORS")
    # 3. no SCS privilege left in draw_profile (mkfig copied the SCS colours into SOLVER_COLORS already)
    for base in ("scs333_cpu", "scs333_cudss"):
        if mf.SOLVER_COLORS.get(base) != mf.SCS_STYLE.get(base, (None,))[0]:
            die(f"mkfig did not copy {base}'s colour into SOLVER_COLORS")
    mf.SCS_STYLE.clear()
    # 5. the palette: every solver its fixed colour, no two solvers one colour
    bad = [f"{b}: {mf.SOLVER_COLORS.get(b)} (want {COLOURS[s]})" for b, s in SOLVER_OF.items()
           if s in COLOURS and mf.SOLVER_COLORS.get(b) != COLOURS[s]]
    if bad:
        die(f"colours differ from the fixed palette: {bad}")
    by_colour: dict = {}
    for b, s in SOLVER_OF.items():
        by_colour.setdefault(mf.SOLVER_COLORS[b], set()).add(s)
    shared = {c: sorted(s) for c, s in by_colour.items() if len(s) > 1}
    if shared:
        die(f"different solvers share a colour: {shared}")
    print("mkfig_readme: neutral (one colour per solver, solid lines of width 2.0 for every solver, bars in each "
          "solver's colour, no bold label, no SCS draw order or zorder); palette "
          + ", ".join(f"{s} {c}" for s, c in COLOURS.items()))


code = compile(head + "readme_hook(mf)\nmf.main()\n", str(MKFIG), "exec")
exec(code, {"__name__": "__main__", "__file__": str(MKFIG), "readme_hook": readme_hook})
