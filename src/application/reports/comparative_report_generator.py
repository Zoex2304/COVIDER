# ===================================================================
# File: src/application/reports/comparative_report_generator.py
# (File baru dibuat berdasarkan permintaan)
# ===================================================================

import logging
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter
import pandas as pd
import numpy as np
from typing import List

class ComparativeReportGenerator:
    """
    Generate visualizations for comparing different countries or metrics.
    """
    
    def __init__(self, figure_size: tuple = (14, 10)):
        self._figure_size = figure_size
        self._logger = logging.getLogger(self.__class__.__name__)
        plt.switch_backend("Agg")

    def generate_country_comparison_chart(
        self, 
        data: pd.DataFrame, 
        countries: List[str], 
        metric: str = "Confirmed"
    ) -> Figure:
        """
        Generate a multi-line chart comparing a metric over time for several countries.
        """
        self._logger.info(f"Generating {metric} timeline comparison for {countries}")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Get colormap
        colormap = plt.get_cmap('tab10')
        colors = [colormap(i) for i in np.linspace(0, 1, len(countries))]
        
        for idx, country in enumerate(countries):
            country_data = data[data["Country/Region"] == country]
            if country_data.empty:
                self._logger.warning(f"No data for country: {country}")
                continue
                
            timeline = country_data.groupby("ObservationDate")[metric].sum()
            
            # Filter out zero values at the beginning for a cleaner log plot if needed
            if timeline.sum() > 0:
                ax.plot(timeline.index, 
                       timeline.values.astype(float), 
                       label=country, 
                       color=colors[idx], 
                       linewidth=2.5, 
                       marker='o', 
                       markersize=4, 
                       alpha=0.8)

        ax.set_title(f"Comparison of {metric} Cases Over Time", 
                    fontsize=18, fontweight="bold", pad=20)
        ax.set_xlabel("Date", fontsize=12)
        ax.set_ylabel(f"Number of {metric} Cases", fontsize=12)
        ax.legend(loc="upper left", fontsize=10)
        ax.grid(True, alpha=0.4, linestyle="--")
        
        # Format axes
        fig.autofmt_xdate(rotation=45)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        
        plt.tight_layout()
        return fig

    def generate_metric_comparison_chart(
        self, 
        country_data: pd.DataFrame, 
        n: int = 20
    ) -> Figure:
        """
        Generate a stacked bar chart comparing case composition (Active, Deaths, Recovered)
        for the top N countries.
        """
        self._logger.info(f"Generating case composition chart for top {n} countries")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        top_data = country_data.nlargest(n, "Confirmed").sort_values("Confirmed", ascending=True)
        
        countries = top_data["Country/Region"]
        active = top_data["Active"]
        deaths = top_data["Deaths"]
        recovered = top_data["Recovered"]
        
        # Create stacked bars
        ax.barh(countries, active, label="Active", color="#f39c12", height=0.8)
        ax.barh(countries, deaths, left=active, label="Deaths", color="#e74c3c", height=0.8)
        ax.barh(countries, recovered, left=active + deaths, label="Recovered", color="#2ecc71", height=0.8)
        
        ax.set_title(f"Top {n} Countries - Case Composition", 
                    fontsize=18, fontweight="bold", pad=20)
        ax.set_xlabel("Total Cases", fontsize=12)
        ax.set_ylabel("Country", fontsize=12)
        ax.legend(loc="lower right", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--", axis="x")
        
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        
        plt.tight_layout()
        return fig