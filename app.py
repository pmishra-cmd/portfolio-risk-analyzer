"""
app.py - Portfolio Risk Analyzer, the glow-up.     python app.py

Reuses the input side of the original app (basic_app.py) and swaps the single
pie chart for three pages of charts and some honest fashion advice.
"""
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

import advanced_math
import basic_app
import reality_check
from basic_app import BACKGROUND, CHART_COLORS, DARK_PINK, PINK, TEXT

PLUM = "#7B4B94"
PINKS = LinearSegmentedColormap.from_list("pinks", ["#FFFFFF", "#F8BBD0", DARK_PINK])


def style(ax, title):
    ax.set_facecolor("#FFFAFC")
    ax.set_title(title, color=DARK_PINK, fontsize=11, fontweight="bold")
    ax.tick_params(colors=TEXT, labelsize=8)
    for side, spine in ax.spines.items():
        spine.set_visible(side in ("left", "bottom"))
        spine.set_color(PINK)


def verdict(a):
    """The app's opinion, in one or two sentences."""
    names = list(a["correlation"].columns)
    top = int(a["risk_share"].argmax())
    drop = -a["drawdown"].min()
    mood = ("Runway drama: gorgeous, but bring a seatbelt." if drop > .4 else
            "A statement piece. Some turbulence included." if drop > .2 else "Capsule wardrobe energy: calm and classic.")
    return (f"{mood} {names[top]} is {a['weights'][top]:.0%} of your money but {a['risk_share'][top]:.0%} of your risk.")


def draw_overview(fig, a):
    fig.clear()
    names = list(a["correlation"].columns)
    axes = fig.subplots(2, 2)
    axes[0, 0].plot(a["value"], color=DARK_PINK, linewidth=1.4)
    axes[0, 0].axhline(a["value"].iloc[0], color=PLUM, linestyle="--", linewidth=.8)
    axes[0, 0].yaxis.set_major_formatter(lambda x, _: f"${x:,.0f}")
    style(axes[0, 0], "Your money over time")
    axes[0, 1].pie(a["weights"], labels=names, autopct="%1.0f%%", colors=CHART_COLORS, textprops={"color": TEXT, "fontsize": 8})
    axes[0, 1].set_title("Asset allocation", color=DARK_PINK, fontsize=11, fontweight="bold")
    axes[1, 0].fill_between(a["drawdown"].index, a["drawdown"], color=PINK, alpha=.7)
    axes[1, 0].yaxis.set_major_formatter(PercentFormatter(1, 0))
    style(axes[1, 0], "Drawdown: how far below the best day")
    axes[1, 1].hist(a["daily"], bins=50, color="#CE93D8")
    axes[1, 1].axvline(-a["var_95"], color=DARK_PINK, linestyle="--", label=f"Bad day (95% VaR): {-a['var_95']:.1%}")
    axes[1, 1].xaxis.set_major_formatter(PercentFormatter(1, 0))
    axes[1, 1].legend(fontsize=8, frameon=False, labelcolor=TEXT)
    style(axes[1, 1], "Daily ups and downs")
    finish(fig, axes[0, 0], axes[1, 0])


def draw_risk(fig, a):
    fig.clear()
    names = list(a["correlation"].columns)
    left, right = fig.subplots(1, 2)
    left.imshow(a["correlation"], cmap=PINKS, vmin=0, vmax=1)
    for i in range(len(names)):
        for j in range(len(names)):
            value = a["correlation"].iloc[i, j]
            left.text(j, i, f"{value:.2f}", ha="center", va="center", fontsize=9, color="white" if value > .7 else TEXT)
    left.set_xticks(range(len(names)), names)
    left.set_yticks(range(len(names)), names)
    style(left, "Who moves together? (correlation)")
    x = range(len(names))
    right.bar([i - .2 for i in x], a["weights"], .4, color="#F8BBD0", label="Share of money")
    right.bar([i + .2 for i in x], a["risk_share"], .4, color=DARK_PINK, label="Share of risk")
    right.set_xticks(x, names)
    right.yaxis.set_major_formatter(PercentFormatter(1, 0))
    right.legend(fontsize=8, frameon=False, labelcolor=TEXT)
    style(right, "Where the risk really comes from")
    finish(fig)


def draw_mixes(fig, a):
    fig.clear()
    ax = fig.add_subplot()
    ax.scatter(a["mix_risk"], a["mix_return"], s=6, color="#F48FB1", alpha=.35, label="4,000 random mixes")
    best = a["mix_risk"].argmin()
    ax.scatter(a["mix_risk"][best], a["mix_return"][best], marker="D", s=80, color=PLUM, label="Calmest mix")
    ax.scatter(*a["my_point"], marker="*", s=320, color=DARK_PINK, edgecolor="white", label="Your mix", zorder=3)
    ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.set_xlabel("Risk (yearly volatility)", color=TEXT)
    ax.set_ylabel("Average yearly return in this period", color=TEXT)
    ax.legend(frameon=False, labelcolor=TEXT)
    style(ax, "Other ways you could have styled the same stocks")
    finish(fig)


def draw_reality(fig, a):
    """Would the app's daily warning have worked in the past?"""
    fig.clear()
    ax = fig.add_subplot()
    if len(a["daily"]) < reality_check.WINDOW + 60:
        ax.text(.5, .5, "Pick 2 or 5 years.\nI need a year of history before I can judge.", ha="center", va="center",
                color=DARK_PINK, fontsize=13)
        ax.axis("off")
        return finish(fig)
    test = reality_check.var_backtest(a["daily"].values)
    days = a["daily"].index[reality_check.WINDOW:]
    broken = test["broken"]
    ax.scatter(days[~broken], test["actual"][~broken], s=5, color="#CE93D8", label="Normal day")
    ax.scatter(days[broken], test["actual"][broken], s=22, color=DARK_PINK, label="Worse than the warning")
    ax.plot(days, test["limits"], color=PLUM, linewidth=1.3, label="Warning, using only earlier days")
    ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.legend(frameon=False, labelcolor=TEXT, fontsize=8)
    style(ax, f"Reality check: {test['breaches']} of {test['days']} days broke the warning ({test['rate']:.1%}, target 5%)")
    finish(fig, ax)


def finish(fig, *date_axes):
    for ax in date_axes:
        ax.tick_params(axis="x", rotation=25)
    fig.set_facecolor("white")
    fig.tight_layout()


PAGES = {"Overview": draw_overview, "Risk": draw_risk, "What if?": draw_mixes, "Reality check": draw_reality}


class GlowUpApp(basic_app.PortfolioApp):
    def build_charts(self, frame):
        look = ttk.Style()
        look.theme_use("clam")
        look.configure("TNotebook", background=BACKGROUND, borderwidth=0)
        look.configure("TNotebook.Tab", background="#F8BBD0", foreground=TEXT, padding=(16, 6))
        look.map("TNotebook.Tab", background=[("selected", DARK_PINK)], foreground=[("selected", "white")])
        self.opinion = tk.Label(frame, text="Pick your stocks. I will be honest.", bg="white", fg=DARK_PINK,
                                font=("Georgia", 14, "italic"), pady=8, wraplength=760)
        self.opinion.pack(fill="x")
        tabs = ttk.Notebook(frame)
        tabs.pack(fill="both", expand=True)
        self.pages = {}
        for name in PAGES:
            page = tk.Frame(tabs, bg="white")
            tabs.add(page, text=name)
            canvas = FigureCanvasTkAgg(Figure(figsize=(8.5, 6)), page)
            canvas.get_tk_widget().pack(fill="both", expand=True)
            self.pages[name] = canvas

    def draw_charts(self, r):
        a = self.advanced
        for name, draw in PAGES.items():
            draw(self.pages[name].figure, a)
            self.pages[name].draw()
        self.opinion.config(text=verdict(a))

    def show_results(self, r):
        super().show_results(r)
        a = self.advanced = advanced_math.analyze(self.last_prices, self.read_inputs())
        self.results.insert("end", "\nTHE FINE PRINT\n"
                            f"Sharpe ratio:     {a['sharpe']:.2f}\n"
                            f"Worst drawdown:   {a['drawdown'].min():.1%}\n"
                            f"Bad day (VaR95):  {-a['var_95']:.1%}\n"
                            f"Avg awful day:    {-a['shortfall_95']:.1%}\n")

    def clear(self):
        for box in self.ticker_boxes + self.amount_boxes:
            box.delete(0, "end")
        self.results.delete("1.0", "end")
        for canvas in self.pages.values():
            canvas.figure.clear()
            canvas.draw()
        self.opinion.config(text="A blank canvas. Very minimalist.")
        self.status.config(text="Type your stocks, then click Analyze.")


if __name__ == "__main__":
    window = tk.Tk()
    app = GlowUpApp(window)
    window.mainloop()
