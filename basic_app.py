"""
basic_app.py
------------
The original, simple version. app.py builds on top of it.
STEP 3 of the project: the WINDOW the user sees (the GUI).

Run this file to start the program:
    python basic_app.py

What this file does:
    1. Draws a pink window with boxes to type stocks and dollar amounts.
    2. When the user clicks "Analyze", it checks the typed input,
       gets the prices (stock_data.py), does the math (risk_math.py),
       and shows the results as text and as a pie chart.

Libraries used here:
    tkinter    -> builds the window, boxes and buttons (comes with Python)
    matplotlib -> draws the pie chart, which we place inside the window
"""

import tkinter as tk
from tkinter import messagebox

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import stock_data   # our file that gets the prices
import risk_math    # our file that does the calculations


# Colors (all in one place so the look is easy to change)
BACKGROUND = "#FFF0F5"   # very light pink
PINK = "#F48FB1"         # main pink
DARK_PINK = "#D63384"    # darker pink for titles
TEXT = "#5A3E4B"         # soft plum color for writing

# One pastel color per stock, for the pie chart.
CHART_COLORS = ["#F48FB1", "#CE93D8", "#F8BBD0", "#B39DDB", "#FFAB91"]

NUMBER_OF_ROWS = 5   # how many stocks the user can enter

# Example portfolio that is already filled in when the app opens:
# e.l.f. Beauty, Ulta Beauty, Lululemon, Bath & Body Works, Estee Lauder.
EXAMPLE = [("ELF", "3000"), ("ULTA", "2500"), ("LULU", "2000"), ("BBWI", "1500"), ("EL", "1000")]


class PortfolioApp:
    """Everything about the window lives in this class."""

    def __init__(self, root):
        # "root" is the main window that tkinter gives us.
        self.root = root
        self.root.title("Portfolio Risk Analyzer")
        self.root.configure(bg=BACKGROUND)

        # Title at the top.
        tk.Label(root, text="Portfolio Risk Analyzer", font=("Georgia", 22, "bold"),
                 bg=BACKGROUND, fg=DARK_PINK).pack(pady=10)

        # Left side = inputs and results, right side = charts.
        left = tk.Frame(root, bg=BACKGROUND)
        left.pack(side="left", fill="y", padx=15, pady=(0, 15))
        right = tk.Frame(root, bg="white")
        right.pack(side="left", fill="both", expand=True, padx=(0, 15), pady=(0, 15))

        self.build_inputs(left)
        self.build_charts(right)

    # ------------------------------------------------------------------
    # BUILDING THE WINDOW
    # ------------------------------------------------------------------
    def build_inputs(self, frame):
        """Text boxes, time period, buttons and the results box."""
        tk.Label(frame, text="Ticker", bg=BACKGROUND, fg=TEXT).grid(row=0, column=0, sticky="w")
        tk.Label(frame, text="Amount ($)", bg=BACKGROUND, fg=TEXT).grid(row=0, column=1, sticky="w")

        # Make the rows of text boxes. We keep them in two lists
        # so we can read what the user typed later.
        self.ticker_boxes = []
        self.amount_boxes = []
        for i in range(NUMBER_OF_ROWS):
            # bg/fg are set so the boxes stay white even in Mac dark mode,
            # and the highlight options give each box a thin pink border.
            ticker_box = tk.Entry(frame, width=10, bg="white", fg=TEXT, insertbackground=TEXT,
                                  relief="flat", highlightthickness=1, highlightbackground=PINK)
            ticker_box.grid(row=i + 1, column=0, pady=2, sticky="w")
            amount_box = tk.Entry(frame, width=10, bg="white", fg=TEXT, insertbackground=TEXT,
                                  relief="flat", highlightthickness=1, highlightbackground=PINK)
            amount_box.grid(row=i + 1, column=1, pady=2, sticky="w")

            # Fill in the example portfolio.
            ticker_box.insert(0, EXAMPLE[i][0])
            amount_box.insert(0, EXAMPLE[i][1])

            self.ticker_boxes.append(ticker_box)
            self.amount_boxes.append(amount_box)

        # Drop-down menu for the time period.
        tk.Label(frame, text="Time period", bg=BACKGROUND, fg=TEXT).grid(row=6, column=0, sticky="w", pady=8)
        self.period = tk.StringVar(value="1 year")
        period_menu = tk.OptionMenu(frame, self.period, *stock_data.PERIODS)
        period_menu.config(bg=BACKGROUND, fg=TEXT, highlightthickness=0)   # pink look, no dark border
        period_menu.grid(row=6, column=1, sticky="w")

        # Tick box: use the offline sample file instead of the internet.
        self.use_sample = tk.BooleanVar(value=False)
        tk.Checkbutton(frame, text="Use sample data (no internet)", variable=self.use_sample,
                       bg=BACKGROUND, fg=TEXT).grid(row=7, column=0, columnspan=2, sticky="w")

        # Buttons. On a Mac, normal tk.Button ignores background colors,
        # so we use a colored Label and make it clickable with bind().
        # "<Button-1>" means "left mouse click".
        analyze_button = tk.Label(frame, text="Analyze", bg=DARK_PINK, fg="white",
                                  font=("Helvetica", 13, "bold"), pady=8, cursor="hand2")
        analyze_button.grid(row=8, column=0, pady=10, padx=(0, 5), sticky="ew")
        analyze_button.bind("<Button-1>", lambda event: self.analyze())

        clear_button = tk.Label(frame, text="Clear", bg=PINK, fg="white",
                                font=("Helvetica", 13, "bold"), pady=8, cursor="hand2")
        clear_button.grid(row=8, column=1, pady=10, padx=(5, 0), sticky="ew")
        clear_button.bind("<Button-1>", lambda event: self.clear())

        # A small line that tells the user what is happening.
        self.status = tk.Label(frame, text="Type your stocks, then click Analyze.",
                               bg=BACKGROUND, fg=TEXT)
        self.status.grid(row=9, column=0, columnspan=2, sticky="w")

        # The box where the results are written. Courier has letters that
        # are all the same width, so the table lines up.
        self.results = tk.Text(frame, width=40, height=24, font=("Courier", 12),
                               bg="white", fg=TEXT, relief="flat", padx=8, pady=8,
                               highlightthickness=1, highlightbackground=PINK)
        self.results.grid(row=10, column=0, columnspan=2, pady=(5, 0))

    def build_charts(self, frame):
        """Make a matplotlib picture and place it inside the window."""
        # A matplotlib "Figure" is a blank page we can draw charts on.
        self.figure = Figure(figsize=(5, 5))

        # FigureCanvasTkAgg is the bridge that puts the figure inside tkinter.
        self.canvas = FigureCanvasTkAgg(self.figure, master=frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # WHAT HAPPENS WHEN BUTTONS ARE CLICKED
    # ------------------------------------------------------------------
    def analyze(self):
        """Runs when the user clicks 'Analyze'."""

        # 1. Read and check what the user typed.
        try:
            amounts = self.read_inputs()
        except ValueError as problem:
            messagebox.showwarning("Please check your input", str(problem))
            return

        # 2. Get the prices (from the internet or the sample file).
        tickers = list(amounts.keys())
        self.status.config(text="Getting prices...")
        self.root.update_idletasks()   # show the message right away
        try:
            if self.use_sample.get():
                prices = stock_data.load_sample_prices(tickers, self.period.get())
            else:
                prices = stock_data.download_prices(tickers, self.period.get())
        except Exception as problem:
            # For example: a fake ticker or no internet connection.
            self.status.config(text="Something went wrong.")
            messagebox.showerror("Could not get prices", str(problem))
            return

        # 3. Do the math.
        self.last_prices = prices   # kept so the advanced app can use them too
        result = risk_math.analyze_portfolio(prices, amounts)

        # 4. Show the results.
        self.show_results(result)
        self.draw_charts(result)
        self.status.config(text="Done!")

    def read_inputs(self):
        """
        Read the boxes and check them (this is the INPUT VALIDATION).
        Returns a dictionary like {"LULU": 3000.0, "SBUX": 2000.0}.
        If something is wrong, it raises a ValueError with a message.
        """
        amounts = {}

        for i in range(NUMBER_OF_ROWS):
            ticker = self.ticker_boxes[i].get().strip().upper()   # " lulu " -> "LULU"
            amount_text = self.amount_boxes[i].get().strip()

            # A fully empty row is fine - the user just has fewer stocks.
            if ticker == "" and amount_text == "":
                continue

            if ticker == "" or amount_text == "":
                raise ValueError("Row " + str(i + 1) + ": please fill in both the ticker and the amount.")

            if ticker in amounts:
                raise ValueError(ticker + " is typed twice.")

            try:
                amount = float(amount_text)
            except ValueError:
                raise ValueError('"' + amount_text + '" is not a number.')

            if amount <= 0:
                raise ValueError("The amount for " + ticker + " must be more than $0.")

            amounts[ticker] = amount

        if len(amounts) == 0:
            raise ValueError("Please type at least one stock and an amount.")

        return amounts

    def clear(self):
        """Empty every box, the results and the charts."""
        for box in self.ticker_boxes + self.amount_boxes:
            box.delete(0, "end")
        self.results.delete("1.0", "end")
        self.figure.clear()
        self.canvas.draw()
        self.status.config(text="Type your stocks, then click Analyze.")

    # ------------------------------------------------------------------
    # SHOWING THE RESULTS
    # ------------------------------------------------------------------
    def show_results(self, r):
        """Write the results into the text box."""
        change = r["end_value"] / r["start_value"] - 1

        text = "YOUR PORTFOLIO\n"
        text += r["start_date"].strftime("%b %d, %Y") + " to " + r["end_date"].strftime("%b %d, %Y") + "\n\n"
        text += "Invested:      $" + format(r["start_value"], ",.2f") + "\n"
        text += "Worth now:     $" + format(r["end_value"], ",.2f") + "\n"
        text += "Total change:  " + format(change, "+.1%") + "\n"
        text += "Avg return:    " + format(r["avg_return"], "+.1%") + " a year\n"
        text += "Volatility:    " + format(r["volatility"], ".1%") + " a year\n"
        text += "Risk level:    " + r["risk_level"] + "\n\n"

        text += "EACH STOCK\n"
        text += "Stock  Weight  Change  Volatility\n"
        for ticker, s in r["stock_stats"].items():
            text += (ticker.ljust(6)
                     + format(r["weights"][ticker], ".0%").rjust(7)
                     + format(s["total_change"], "+.0%").rjust(8)
                     + format(s["volatility"], ".1%").rjust(12) + "\n")

        self.results.delete("1.0", "end")    # remove old text
        self.results.insert("end", text)     # write the new text

    def draw_charts(self, r):
        """Draw a pie chart that shows where the money is (asset allocation)."""
        self.figure.clear()
        tickers = list(r["weights"].keys())

        # add_subplot(1, 1, 1) = one chart that fills the whole page.
        pie = self.figure.add_subplot(1, 1, 1)

        # Each slice is one stock. autopct writes the percent on the slice.
        pie.pie(list(r["weights"].values()), labels=tickers, autopct="%1.0f%%",
                colors=CHART_COLORS[:len(tickers)])
        pie.set_title("Asset Allocation", color=DARK_PINK)

        self.figure.tight_layout()
        self.canvas.draw()   # show the new picture in the window


# ------------------------------------------------------------------
# START THE PROGRAM
# ------------------------------------------------------------------
if __name__ == "__main__":
    window = tk.Tk()          # create the main window
    PortfolioApp(window)      # build everything inside it
    window.mainloop()         # keep the window open and wait for clicks
