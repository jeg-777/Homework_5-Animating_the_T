import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import matplotlib.dates as mdates
from matplotlib.animation import FuncAnimation
from datetime import datetime

from model import SubwayLine


# Creates an animated line plot of actual vs. scheduled daily travel time in February 2026.
def update(frame, dates, actual_vals, sched_vals, line_actual, line_sched, ax):
    # Add one new data point to each line per frame.
    x = dates[: frame + 1]
    line_actual.set_data(x, actual_vals[: frame + 1])
    line_sched.set_data(x, sched_vals[: frame + 1])
    ax.set_title(
        f"Orange Line — Daily Travel Time Through {dates[frame].strftime('%b %d')}",
        color="white",
        fontsize=13,
    )
    return line_actual, line_sched


def init(line_actual, line_sched):
    line_actual.set_data([], [])
    line_sched.set_data([], [])
    return line_actual, line_sched


def main(line: SubwayLine):
    dates = pd.to_datetime(line.dates)
    actual_vals = np.array([line.daily_avg_travel[d] for d in line.dates], dtype=float)
    sched_vals = np.array([line.daily_avg_scheduled[d] for d in line.dates], dtype=float)

    fig, ax = plt.subplots(figsize=(11, 5))
    fig.patch.set_facecolor("#0f0f0f")
    ax.set_facecolor("#1a1a1a")
    ax.set_xlim(dates[0], dates[-1])

    combined = np.concatenate([actual_vals, sched_vals])
    finite_vals = combined[np.isfinite(combined)]

    if finite_vals.size == 0:
        ymin, ymax = 0, 1
    else:
        ymin = finite_vals.min() * 0.95
        ymax = finite_vals.max() * 1.05
        if ymin == ymax:
            ymin -= 1
            ymax += 1

    ax.set_ylim(ymin, ymax)

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator())
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right", color="#cccccc")
    plt.setp(ax.get_yticklabels(), color="#cccccc")
    ax.tick_params(colors="#cccccc")

    for spine in ax.spines.values():
        spine.set_edgecolor("#444444")

    ax.set_xlabel("Date", color="#cccccc")
    ax.set_ylabel("Mean Travel Time (seconds)", color="#cccccc")
    ax.set_title("Orange Line — Daily Travel Time", color="white", fontsize=13)

    blizzard_start = datetime(2026, 2, 22)
    blizzard_end = datetime(2026, 2, 25)
    ax.axvspan(
        blizzard_start,
        blizzard_end,
        color="#ff4444",
        alpha=0.15,
        label="Blizzard (Feb 23–24)",
    )

    line_actual, = ax.plot(
        [],
        [],
        color="#f97316",
        linewidth=2.0,
        marker="o",
        markersize=4,
        label="Actual",
    )
    line_sched, = ax.plot(
        [],
        [],
        color="#60a5fa",
        linewidth=2.0,
        marker="o",
        markersize=4,
        linestyle="--",
        label="Scheduled",
    )

    ax.legend(facecolor="#2a2a2a", labelcolor="white", edgecolor="#444444")

    anim = FuncAnimation(
        fig,
        update,
        frames=len(dates),
        init_func=lambda: init(line_actual, line_sched),
        fargs=(dates, actual_vals, sched_vals, line_actual, line_sched, ax),
        interval=200,
        blit=True,
    )

    anim.save("mbta_orange_animation_a.mp4", writer="ffmpeg", fps=5, dpi=150)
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