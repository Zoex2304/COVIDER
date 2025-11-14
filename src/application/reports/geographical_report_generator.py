# ===================================================================
# File: src/application/reports/geographical_report_generator.py
# ===================================================================

import logging
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter
import pandas as pd
import numpy as np


class GeographicalReportGenerator:
    """Generate geographical/regional visualizations"""
    
    def __init__(self, figure_size: tuple = (12, 8)):
        self._figure_size = figure_size
        self._logger = logging.getLogger(self.__class__.__name__)
        plt.switch_backend("Agg")
    
    def generate_top_countries_chart(
        self, 
        data: pd.DataFrame, 
        n: int = 20,
        metric: str = "Confirmed"
    ) -> Figure:
        """Generate horizontal bar chart for top countries"""
        self._logger.info(f"Generating top {n} countries chart")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Sort and get top N
        top_data = data.nlargest(n, metric)
        
        # Create horizontal bar chart dengan colormap yang benar
        colormap = plt.get_cmap('RdYlGn_r')
        colors = [colormap(i) for i in np.linspace(0.3, 0.9, len(top_data))]
        bars = ax.barh(top_data["Country/Region"], top_data[metric], color=colors)
        
        # Add value labels
        for bar in bars:
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, 
                   f'{int(width):,}',
                   ha='left', va='center', fontsize=9, fontweight='bold')
        
        ax.set_title(f"Top {n} Countries by {metric} Cases", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel(f"{metric} Cases", fontsize=12)
        ax.set_ylabel("Country", fontsize=12)
        ax.grid(True, alpha=0.3, linestyle="--", axis="x")
        
        # Invert y-axis to show highest at top
        ax.invert_yaxis()
        
        # Format x-axis with commas
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        
        plt.tight_layout()
        return fig
    
    def generate_stacked_bar_comparison(self, data: pd.DataFrame, n: int = 15) -> Figure:
        """Generate stacked bar chart showing case composition"""
        self._logger.info("Generating stacked bar comparison")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Get top N countries
        top_data = data.nlargest(n, "Confirmed")
        
        countries = top_data["Country/Region"]
        recovered = top_data["Recovered"]
        deaths = top_data["Deaths"]
        active = top_data["Active"]
        
        # Create stacked bars
        ax.barh(countries, recovered, label="Recovered", color="#2ecc71")
        ax.barh(countries, deaths, left=recovered, label="Deaths", color="#e74c3c")
        ax.barh(countries, active, left=recovered + deaths, label="Active", color="#f39c12")
        
        ax.set_title(f"Top {n} Countries - Case Composition", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Number of Cases", fontsize=12)
        ax.set_ylabel("Country", fontsize=12)
        ax.legend(loc="lower right", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--", axis="x")
        ax.invert_yaxis()
        
        # Format x-axis
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        
        plt.tight_layout()
        return fig
    
    def generate_mortality_comparison(self, data: pd.DataFrame, n: int = 20) -> Figure:
        """Generate chart comparing mortality rates"""
        self._logger.info("Generating mortality comparison chart")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Filter and sort by CFR
        filtered = data[data["Confirmed"] >= 100].nlargest(n, "CFR")
        
        # Gunakan colormap yang benar
        colormap = plt.get_cmap('Reds')
        colors = [colormap(i) for i in np.linspace(0.4, 0.9, len(filtered))]
        bars = ax.barh(filtered["Country/Region"], filtered["CFR"], color=colors)
        
        # Add value labels
        for bar in bars:
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, 
                   f'{width:.2f}%',
                   ha='left', va='center', fontsize=9, fontweight='bold')
        
        ax.set_title(f"Top {n} Countries by Case Fatality Rate (CFR)", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("CFR (%)", fontsize=12)
        ax.set_ylabel("Country", fontsize=12)
        ax.grid(True, alpha=0.3, linestyle="--", axis="x")
        ax.invert_yaxis()
        
        plt.tight_layout()
        return fig
    
    def generate_recovery_comparison(self, data: pd.DataFrame, n: int = 20) -> Figure:
        """Generate chart comparing recovery rates"""
        self._logger.info("Generating recovery comparison chart")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Filter and sort by recovery rate
        filtered = data[data["Confirmed"] >= 100].nlargest(n, "RecoveryRate")
        
        # Gunakan colormap yang benar
        colormap = plt.get_cmap('Greens')
        colors = [colormap(i) for i in np.linspace(0.4, 0.9, len(filtered))]
        bars = ax.barh(filtered["Country/Region"], filtered["RecoveryRate"], color=colors)
        
        # Add value labels
        for bar in bars:
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, 
                   f'{width:.2f}%',
                   ha='left', va='center', fontsize=9, fontweight='bold')
        
        ax.set_title(f"Top {n} Countries by Recovery Rate", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Recovery Rate (%)", fontsize=12)
        ax.set_ylabel("Country", fontsize=12)
        ax.grid(True, alpha=0.3, linestyle="--", axis="x")
        ax.invert_yaxis()
        
        plt.tight_layout()
        return fig
    
    def generate_case_distribution_pie(self, data: pd.DataFrame) -> Figure:
        """Generate pie chart for top countries"""
        self._logger.info("Generating case distribution pie chart")
        
        fig, ax = plt.subplots(figsize=(10, 10))
        
        # Get top 10 countries and group rest as "Others"
        top_10 = data.nlargest(10, "Confirmed")
        others_sum = data.iloc[10:]["Confirmed"].sum()
        
        countries = list(top_10["Country/Region"]) + ["Others"]
        values = list(top_10["Confirmed"]) + [others_sum]
        
        # Gunakan colormap yang benar
        colormap = plt.get_cmap('Set3')
        colors = [colormap(i) for i in np.linspace(0, 1, len(countries))]
        
        # Handle pie chart return values dengan benar
        pie_result = ax.pie(
            values, 
            labels=countries, 
            autopct='%1.1f%%',
            startangle=90,
            colors=colors,
            textprops={'fontsize': 10, 'fontweight': 'bold'}
        )
        
        # Unpack result dengan aman
        if len(pie_result) == 3:
            wedges, texts, autotexts = pie_result
        else:
            wedges, texts = pie_result
            autotexts = []
        
        # Make percentage text more readable
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(9)
        
        ax.set_title("Global Case Distribution by Country (Top 10)", 
                    fontsize=16, fontweight="bold", pad=20)
        
        plt.tight_layout()
        return fig
    
    def generate_province_breakdown(
        self, 
        data: pd.DataFrame, 
        country: str
    ) -> Figure:
        """Generate breakdown by province for a country"""
        self._logger.info(f"Generating province breakdown for {country}")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Get top provinces
        top_provinces = data.nlargest(15, "Confirmed")
        
        # Gunakan colormap yang benar
        colormap = plt.get_cmap('viridis')
        colors = [colormap(i) for i in np.linspace(0.2, 0.9, len(top_provinces))]
        bars = ax.barh(top_provinces["Province/State"], 
                      top_provinces["Confirmed"], color=colors)
        
        # Add value labels
        for bar in bars:
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, 
                   f'{int(width):,}',
                   ha='left', va='center', fontsize=9, fontweight='bold')
        
        ax.set_title(f"{country} - Cases by Province/State", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Confirmed Cases", fontsize=12)
        ax.set_ylabel("Province/State", fontsize=12)
        ax.grid(True, alpha=0.3, linestyle="--", axis="x")
        ax.invert_yaxis()
        
        # Format x-axis
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        
        plt.tight_layout()
        return fig