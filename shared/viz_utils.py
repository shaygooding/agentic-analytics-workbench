"""
viz_utils.py
------------
One helper, save_and_show(), that saves a chart to the project's figures/
folder AND displays it in the notebook. Adapted from Ryan Bouchard's
save-and-show pattern.

Why: every chart gets saved the same way (same folder, format, and quality),
so viz can QA the saved file and writer can embed it without rerunning code.

How to use in a notebook (notebooks/ is three levels below the repo root):

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path.cwd().parents[2] / "shared"))
    from viz_utils import save_and_show

    save_and_show(fig, "repeat_rate_by_channel")    # matplotlib figure
    save_and_show(plot, "repeat_rate_by_channel")   # plotnine plot
"""

from pathlib import Path

# Image quality and default size (inches). 200 dpi is sharp on big screens.
DPI = 200
DEFAULT_SIZE = (10, 5.5)  # roughly 16:9, fits a slide


def _find_figures_folder() -> Path:
    """
    Find the project's figures/ folder.

    Notebooks run from projects/<name>/notebooks/, so we look for a sibling
    figures/ folder first, then one in the current folder.
    """
    here = Path.cwd()
    for candidate in (here.parent / "figures", here / "figures"):
        if candidate.is_dir():
            return candidate
    # If none exists yet, create figures/ next to the notebooks folder
    fallback = here.parent / "figures"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


def save_and_show(chart, name: str, folder: Path | None = None) -> Path:
    """
    Save a chart as a PNG and display it.

    chart  : a matplotlib Figure or a plotnine ggplot object
    name   : lowercase descriptive file name, no extension
             (e.g. "repeat_rate_by_channel")
    folder : optional override for where to save

    Returns the path of the saved file (handy for QA and for the report).
    """
    # Keep file names consistent: lowercase, underscores, no spaces
    clean_name = name.strip().lower().replace(" ", "_").removesuffix(".png")
    out_folder = Path(folder) if folder else _find_figures_folder()
    out_path = out_folder / f"{clean_name}.png"

    # --- plotnine charts have a .draw() method and their own .save() ---
    if hasattr(chart, "draw") and hasattr(chart, "save"):
        chart.save(out_path, dpi=DPI, width=DEFAULT_SIZE[0],
                   height=DEFAULT_SIZE[1], verbose=False)
        _display(chart)

    # --- matplotlib figures have .savefig() ---
    elif hasattr(chart, "savefig"):
        # bbox_inches="tight" trims extra white space and prevents clipped titles
        chart.savefig(out_path, dpi=DPI, bbox_inches="tight")
        _display(chart)

    else:
        raise TypeError(
            "save_and_show expects a matplotlib Figure or a plotnine plot. "
            "For a matplotlib Axes, pass ax.figure instead."
        )

    print(f"Saved: {out_path}  → next step: run chart-vision-qa on this file")
    return out_path


def _display(chart) -> None:
    """Show the chart inline if we're in a notebook; do nothing otherwise."""
    try:
        from IPython.display import display
        display(chart)
    except ImportError:
        pass  # running as a plain script, nothing to show
