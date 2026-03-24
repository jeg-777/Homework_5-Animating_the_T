import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.animation import FuncAnimation
from datetime import datetime

from acquire import get_february_dataframe, get_ordered_stops
from model import SubwayLine

#creates animation of line plot (actual vs scheduled daily travel time in february 2026

def update(frame, dates, actual_vals, sched_vals, line_actual, line_sched, ax):
    #one new data point to each line per frame
    x = dates[:frame + 1]
    line_actual.set_data(x, actual_vals[:frame + 1])
    line_sched.set_data(x, sched_vals[:frame + 1])
    ax.set_title(f"Orange Line — Daily Travel Time Through {dates[frame].strftime('%b %d')}")
    return line_actual, line_sched

def main():
    # build model
    df    = get_february_dataframe()
    stops = get_ordered_stops()
    line  = SubwayLine(route_name="Orange Line", route_id="Orange",
                       df=df, stop_names=stops)
    # Prepare data from computed fields
    dates       = [datetime.strptime(d, "%Y-%m-%d") for d in line.dates]
    actual_vals = [line.daily_avg_travel.get(d, float("nan")) for d in line.dates]
    sched_vals  = [line.daily_avg_scheduled.get(d, float("nan")) for d in line.dates]

    # set up plot
    fig, ax = plt.subplots(figsize=(11, 5))
    fig.patch.set_facecolor("#0f0f0f")
    ax.set_facecolor("#1a1a1a")
    ax.set_xlim(dates[0], dates[-1])
    all_vals = [v for v in actual_vals + sched_vals if not __import__("math").isnan(v)]
    ymin = min(all_vals) * 0.90
    ymax = max(all_vals) * 1.10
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

    # Blizzard shading: Feb 23–24
    blizzard_start = datetime(2026, 2, 22)
    blizzard_end   = datetime(2026, 2, 25)
    ax.axvspan(blizzard_start, blizzard_end, color="#ff4444", alpha=0.15, label="Blizzard (Feb 23–24)")
    line_actual, = ax.plot([], [], color="#f97316", linewidth=2.0,
                           marker="o", markersize=4, label="Actual")
    line_sched,  = ax.plot([], [], color="#60a5fa", linewidth=2.0,
                           marker="o", markersize=4, linestyle="--", label="Scheduled")
    ax.legend(facecolor="#2a2a2a", labelcolor="white", edgecolor="#444444")

    #animate
    anim = FuncAnimation(
        fig,
        update,
        frames=len(dates),
        fargs=(dates, actual_vals, sched_vals, line_actual, line_sched, ax),
        interval=200,
        blit=True,
    )

    #save
    anim.save("mbta_orange_animation_a.mp4", writer="ffmpeg", fps=5, dpi=150)
    plt.show()

#runs plot, saving it as mp4 and displaying a preview
if __name__ == "__main__":
    main()