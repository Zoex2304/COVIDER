# ===================================================================
# File: src/application/reports/time_series_report_generator.py
# ===================================================================

import logging
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter
import pandas as pd
from typing import Optional, List
import numpy as np


class TimeSeriesReportGenerator:
    """Generate time series visualizations"""
    
    def __init__(self, figure_size: tuple = (12, 7)):
        self._figure_size = figure_size
        self._logger = logging.getLogger(self.__class__.__name__)
        plt.switch_backend("Agg")
    
    def generate_global_timeline(self, data: pd.DataFrame) -> Figure:
        """Generate global timeline chart with all metrics"""
        self._logger.info("Generating global timeline chart")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Plot lines
        ax.plot(data["ObservationDate"], data["Confirmed"], 
                label="Confirmed", color="#1f77b4", linewidth=2)
        ax.plot(data["ObservationDate"], data["Deaths"], 
                label="Deaths", color="#d62728", linewidth=2)
        ax.plot(data["ObservationDate"], data["Recovered"], 
                label="Recovered", color="#2ca02c", linewidth=2)
        ax.plot(data["ObservationDate"], data["Active"], 
                label="Active", color="#ff7f0e", linewidth=2)
        
        # Formatting
        ax.set_title("Global COVID-19 Timeline", fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Date", fontsize=12)
        ax.set_ylabel("Number of Cases", fontsize=12)
        ax.legend(loc="upper left", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--")
        
        # Format x-axis dates
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
        plt.xticks(rotation=45, ha="right")
        
        # Format y-axis with commas
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        
        plt.tight_layout()
        return fig
    
    def generate_daily_new_cases(self, data: pd.DataFrame) -> Figure:
        """Generate daily new cases chart with moving average"""
        self._logger.info("Generating daily new cases chart")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Bar chart for daily cases
        ax.bar(data["ObservationDate"], data["DailyConfirmed"], 
               color="#3498db", alpha=0.6, label="Daily New Cases")
        
        # Line for moving average if available
        if "MA7DailyConfirmed" in data.columns:
            ax.plot(data["ObservationDate"], data["MA7DailyConfirmed"], 
                   color="#e74c3c", linewidth=2.5, label="7-Day Moving Average")
        
        ax.set_title("Daily New Confirmed Cases", fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Date", fontsize=12)
        ax.set_ylabel("New Cases", fontsize=12)
        ax.legend(loc="upper left", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--", axis="y")
        
        # Format axes
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
        plt.xticks(rotation=45, ha="right")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        
        plt.tight_layout()
        return fig
    
    def generate_growth_rate_chart(self, data: pd.DataFrame) -> Figure:
        """Generate growth rate chart"""
        self._logger.info("Generating growth rate chart")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Get average growth rate by date
        if "ConfirmedGrowthRate" in data.columns:
            daily_growth = data.groupby("ObservationDate")["ConfirmedGrowthRate"].mean()
            
            ax.plot(daily_growth.index, daily_growth.values.astype(float), 
                   color="#9b59b6", linewidth=2, marker="o", markersize=4)
            
            # Add horizontal line at 0
            ax.axhline(y=0, color="red", linestyle="--", alpha=0.5)
            
            ax.set_title("Average Daily Growth Rate", fontsize=16, fontweight="bold", pad=20)
            ax.set_xlabel("Date", fontsize=12)
            ax.set_ylabel("Growth Rate (%)", fontsize=12)
            ax.grid(True, alpha=0.3, linestyle="--")
            
            # Format axes
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
            ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
            plt.xticks(rotation=45, ha="right")
        else:
            ax.text(0.5, 0.5, "Growth rate data not available", 
                   ha="center", va="center", fontsize=14)
            ax.axis("off")
        
        plt.tight_layout()
        return fig
    
    def generate_country_comparison_timeline(
        self, 
        data: pd.DataFrame, 
        countries: List[str],
        metric: str = "Confirmed"
    ) -> Figure:
        """Generate timeline comparison for multiple countries"""
        self._logger.info(f"Generating country comparison for {countries}")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Get colormap - menggunakan cara yang benar
        colormap = plt.get_cmap('tab10')
        colors = [colormap(i) for i in np.linspace(0, 1, len(countries))]
        
        for idx, country in enumerate(countries):
            country_data = data[data["Country/Region"] == country]
            
            if not country_data.empty:
                timeline = country_data.groupby("ObservationDate")[metric].sum()
                ax.plot(timeline.index, timeline.values.astype(float), 
                       label=country, color=colors[idx], 
                       linewidth=2, marker="o", markersize=3)
        
        ax.set_title(f"{metric} Cases - Country Comparison", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Date", fontsize=12)
        ax.set_ylabel(f"{metric} Cases", fontsize=12)
        ax.legend(loc="upper left", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--")
        
        # Format axes
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
        plt.xticks(rotation=45, ha="right")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        
        plt.tight_layout()
        return fig
    
    def generate_cumulative_area_chart(self, data: pd.DataFrame) -> Figure:
        """Generate stacked area chart for cumulative cases"""
        self._logger.info("Generating cumulative area chart")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Prepare data
        dates = data["ObservationDate"]
        
        ax.fill_between(dates, 0, data["Recovered"], 
                       label="Recovered", color="#2ecc71", alpha=0.7)
        ax.fill_between(dates, data["Recovered"], 
                       data["Recovered"] + data["Deaths"],
                       label="Deaths", color="#e74c3c", alpha=0.7)
        ax.fill_between(dates, data["Recovered"] + data["Deaths"], 
                       data["Confirmed"],
                       label="Active", color="#f39c12", alpha=0.7)
        
        ax.set_title("Cumulative Case Distribution", fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Date", fontsize=12)
        ax.set_ylabel("Number of Cases", fontsize=12)
        ax.legend(loc="upper left", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--", axis="y")
        
        # Format axes
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
        plt.xticks(rotation=45, ha="right")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        
        plt.tight_layout()
        return fig
    
    def generate_log_scale_timeline(self, data: pd.DataFrame) -> Figure:
        """Generate timeline with log scale for better visualization of exponential growth"""
        self._logger.info("Generating log scale timeline")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Get colormap for different metrics
        colormap = plt.get_cmap('Set1')
        metrics = ["Confirmed", "Deaths", "Recovered", "Active"]
        colors = [colormap(i) for i in range(len(metrics))]
        
        for idx, metric in enumerate(metrics):
            if metric in data.columns:
                ax.plot(data["ObservationDate"], data[metric], 
                       label=metric, color=colors[idx], linewidth=2)
        
        # Set log scale
        ax.set_yscale('log')
        
        ax.set_title("Global COVID-19 Timeline (Log Scale)", fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Date", fontsize=12)
        ax.set_ylabel("Number of Cases (Log Scale)", fontsize=12)
        ax.legend(loc="upper left", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--", which="both")
        
        # Format axes
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
        plt.xticks(rotation=45, ha="right")
        
        # Format y-axis with log scale appropriate labels
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}' if x >= 1 else f'{x:.1f}'))
        
        plt.tight_layout()
        return fig