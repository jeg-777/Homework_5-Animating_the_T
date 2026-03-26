import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from datetime import datetime

from model import SubwayLine


def update(frame, full_data, visible_data, im, ax, dates):
    """Reveal one new column of the heatmap each frame."""
    visible_data[:, frame] = full_data[:, frame]
    im.set_array(visible_data)
    ax.set_title(
        f"Orange Line — Stop Travel Time Through {dates[frame].strftime('%b %d')}",
        color="white",
        fontsize=12,
    )
    return (im,)


def init(im, visible_data):
    im.set_array(visible_data)
    return (im,)


def main(line: SubwayLine):
    # Prepare data from computed fields only.
    pivot = line.travel_by_stop_and_day
    data = pivot.values.astype(float)
    dates = [datetime.strptime(d, "%Y-%m-%d") for d in line.dates]
    n_stops, n_days = data.shape

    # Fix vmin/vmax from full dataset before animation starts.
    finite_vals = data[np.isfinite(data)]
    if finite_vals.size == 0:
        vmin, vmax = 0, 1
    else:
        vmin = finite_vals.min()
        vmax = finite_vals.max()
        if vmin == vmax:
            vmin -= 1
            vmax += 1

    # Set up figure.
    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor("#0f0f0f")
    ax.set_facecolor("#1a1a1a")

    # Initialize one persistent array with all NaN; reveal one column per frame.
    visible_data = np.full_like(data, np.nan)
    im = ax.imshow(
        visible_data,
        aspect="auto",
        cmap="plasma",
        vmin=vmin,
        vmax=vmax,
        origin="upper",
        interpolation="nearest",
    )

    # Colorbar.
    cbar = fig.colorbar(im, ax=ax, pad=0.02)
    cbar.set_label("Mean Travel Time (seconds)", color="#cccccc")
    cbar.ax.yaxis.set_tick_params(color="#cccccc")
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color="#cccccc")

    # Y-axis: station names.
    ax.set_yticks(range(n_stops))
    ax.set_yticklabels(line.stops, fontsize=8, color="#cccccc")

    # X-axis: dates.
    ax.set_xticks(range(n_days))
    ax.set_xticklabels(
        [d.strftime("%b %d") for d in dates],
        rotation=45,
        ha="right",
        fontsize=7,
        color="#cccccc",
    )

    # Blizzard marker.
    blizzard_col = line.dates.index("2026-02-23")
    ax.axvline(blizzard_col, color="#ff4444", linewidth=1.5, linestyle="--", alpha=0.7)
    ax.text(
        blizzard_col + 0.2,
        n_stops - 0.5,
        "Blizzard",
        color="#ff4444",
        fontsize=8,
        va="bottom",
    )

    ax.set_xlabel("Date", color="#cccccc")
    ax.set_ylabel("Station (North → South)", color="#cccccc")
    ax.set_title("Orange Line — Stop Travel Time", color="white", fontsize=12)

    for spine in ax.spines.values():
        spine.set_edgecolor("#444444")

    plt.tight_layout()

    # Animate.
    anim = FuncAnimation(
        fig,
        update,
        frames=n_days,
        init_func=lambda: init(im, visible_data),
        fargs=(data, visible_data, im, ax, dates),
        interval=200,
        blit=True,
    )

    # Save.
    anim.save("mbta_orange_animation_b.mp4", writer="ffmpeg", fps=5, dpi=150)
    plt.show()


# Runs the animation, saves it as an mp4, and shows a preview.
if __name__ == "__main__":
    from acquire import get_february_dataframe, get_ordered_stops

    df = get_february_dataframe()
    stops = get_ordered_stops()

    line = SubwayLine(
        route_name="Orange Line",
        route_id="Orange",
        df=df,
        stop_names=stops,
    )

    main(line)