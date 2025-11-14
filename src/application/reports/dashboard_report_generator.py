# ===================================================================
# File: src/application/reports/dashboard_report_generator.py
# ===================================================================

import logging
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter
import pandas as pd
import numpy as np
from typing import Dict


class DashboardReportGenerator:
    """Generate comprehensive dashboard visualizations"""
    
    def __init__(self, figure_size: tuple = (20, 12)):
        self._figure_size = figure_size
        self._logger = logging.getLogger(self.__class__.__name__)
        plt.switch_backend("Agg")
    
    def generate_comprehensive_dashboard(
        self, 
        daily_data: pd.DataFrame,
        country_data: pd.DataFrame,
        metrics: Dict
    ) -> Figure:
        """Generate 6-panel comprehensive dashboard"""
        self._logger.info("Generating comprehensive dashboard")
        
        fig = plt.figure(figsize=self._figure_size)
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # Panel 1: KPI Cards (top row, spans 3 columns)
        ax1 = fig.add_subplot(gs[0, :])
        self._add_kpi_cards(ax1, metrics)
        
        # Panel 2: Global Timeline
        ax2 = fig.add_subplot(gs[1, 0:2])
        self._add_timeline_chart(ax2, daily_data)
        
        # Panel 3: Case Distribution Pie
        ax3 = fig.add_subplot(gs[1, 2])
        self._add_distribution_pie(ax3, metrics)
        
        # Panel 4: Top 10 Countries
        ax4 = fig.add_subplot(gs[2, 0:2])
        self._add_top_countries_bar(ax4, country_data)
        
        # Panel 5: Daily New Cases
        ax5 = fig.add_subplot(gs[2, 2])
        self._add_daily_new_cases(ax5, daily_data)
        
        fig.suptitle("COVID-19 Global Dashboard", 
                    fontsize=20, fontweight="bold", y=0.98)
        
        return fig
    
    def _add_kpi_cards(self, ax, metrics: Dict):
        """Add KPI cards to the dashboard"""
        ax.axis('off')
        
        kpis = [
            ("Total Confirmed", metrics.get("total_confirmed", 0), "#3498db"),
            ("Total Deaths", metrics.get("total_deaths", 0), "#e74c3c"),
            ("Total Recovered", metrics.get("total_recovered", 0), "#2ecc71"),
            ("Active Cases", metrics.get("total_active", 0), "#f39c12"),
            ("CFR", f"{metrics.get('global_cfr', 0):.2f}%", "#e74c3c"),
            ("Recovery Rate", f"{metrics.get('global_recovery_rate', 0):.2f}%", "#2ecc71")
        ]
        
        card_width = 1 / len(kpis)
        
        for idx, (label, value, color) in enumerate(kpis):
            x = idx * card_width
            
            # Draw card background
            rect = Rectangle((x + 0.01, 0.1), card_width - 0.02, 0.8,
                           facecolor=color, alpha=0.2, transform=ax.transAxes)
            ax.add_patch(rect)
            
            # Add value
            if isinstance(value, str):
                value_text = value
            else:
                value_text = f"{value:,}"
            
            ax.text(x + card_width/2, 0.6, value_text,
                   ha='center', va='center', transform=ax.transAxes,
                   fontsize=18, fontweight='bold', color=color)
            
            # Add label
            ax.text(x + card_width/2, 0.3, label,
                   ha='center', va='center', transform=ax.transAxes,
                   fontsize=10, color='black')
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
    
    def _add_timeline_chart(self, ax, daily_data: pd.DataFrame):
        """Add timeline chart"""
        ax.plot(daily_data["ObservationDate"], daily_data["Confirmed"], 
               label="Confirmed", color="#3498db", linewidth=2)
        ax.plot(daily_data["ObservationDate"], daily_data["Recovered"], 
               label="Recovered", color="#2ecc71", linewidth=2)
        ax.plot(daily_data["ObservationDate"], daily_data["Deaths"], 
               label="Deaths", color="#e74c3c", linewidth=2)
        
        ax.set_title("Global Timeline", fontsize=12, fontweight="bold")
        ax.set_xlabel("Date", fontsize=10)
        ax.set_ylabel("Cases", fontsize=10)
        ax.legend(loc="upper left", fontsize=8)
        ax.grid(True, alpha=0.3, linestyle="--")
        
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right', fontsize=8)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
    
    def _add_distribution_pie(self, ax, metrics: Dict):
        """Add case distribution pie chart"""
        labels = ['Recovered', 'Deaths', 'Active']
        sizes = [
            metrics.get("total_recovered", 0),
            metrics.get("total_deaths", 0),
            metrics.get("total_active", 0)
        ]
        colors = ['#2ecc71', '#e74c3c', '#f39c12']
        
        # Handle pie chart return values dengan aman
        pie_result = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                           colors=colors, startangle=90)
        
        # Unpack result dengan aman
        if len(pie_result) == 3:
            wedges, texts, autotexts = pie_result
        else:
            wedges, texts = pie_result
            autotexts = []
        
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(9)
            autotext.set_fontweight('bold')
        
        ax.set_title("Case Distribution", fontsize=12, fontweight="bold")
    
    def _add_top_countries_bar(self, ax, country_data: pd.DataFrame):
        """Add top countries bar chart"""
        top_10 = country_data.nlargest(10, "Confirmed")
        
        # Gunakan colormap yang benar
        colormap = plt.get_cmap('viridis')
        colors = [colormap(i) for i in np.linspace(0.2, 0.9, len(top_10))]
        bars = ax.barh(top_10["Country/Region"], top_10["Confirmed"], color=colors)
        
        for bar in bars:
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, 
                   f'{int(width):,}',
                   ha='left', va='center', fontsize=8)
        
        ax.set_title("Top 10 Countries", fontsize=12, fontweight="bold")
        ax.set_xlabel("Confirmed Cases", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--", axis="x")
        ax.invert_yaxis()
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        plt.setp(ax.yaxis.get_majorticklabels(), fontsize=8)
    
    def _add_daily_new_cases(self, ax, daily_data: pd.DataFrame):
        """Add daily new cases mini chart"""
        if "DailyConfirmed" in daily_data.columns:
            ax.bar(daily_data["ObservationDate"], daily_data["DailyConfirmed"], 
                  color="#3498db", alpha=0.7)
            
            if "MA7DailyConfirmed" in daily_data.columns:
                ax.plot(daily_data["ObservationDate"], daily_data["MA7DailyConfirmed"], 
                       color="#e74c3c", linewidth=2)
        
        ax.set_title("Daily New Cases", fontsize=12, fontweight="bold")
        ax.set_xlabel("Date", fontsize=10)
        ax.set_ylabel("Cases", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--", axis="y")
        
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right', fontsize=8)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
    
    def generate_simple_kpi_dashboard(self, metrics: Dict) -> Figure:
        """Generate simple KPI-focused dashboard"""
        self._logger.info("Generating simple KPI dashboard")
        
        fig, axes = plt.subplots(2, 3, figsize=(15, 8))
        fig.suptitle("COVID-19 Key Performance Indicators", 
                    fontsize=18, fontweight="bold")
        
        kpis = [
            ("Total Confirmed", metrics.get("total_confirmed", 0), "#3498db"),
            ("Total Deaths", metrics.get("total_deaths", 0), "#e74c3c"),
            ("Total Recovered", metrics.get("total_recovered", 0), "#2ecc71"),
            ("Active Cases", metrics.get("total_active", 0), "#f39c12"),
            ("Global CFR", f"{metrics.get('global_cfr', 0):.2f}%", "#e74c3c"),
            ("Recovery Rate", f"{metrics.get('global_recovery_rate', 0):.2f}%", "#2ecc71")
        ]
        
        for ax, (label, value, color) in zip(axes.flat, kpis):
            ax.axis('off')
            
            # Background
            rect = Rectangle((0.05, 0.15), 0.9, 0.7,
                           facecolor=color, alpha=0.15, transform=ax.transAxes)
            ax.add_patch(rect)
            
            # Value
            if isinstance(value, str):
                value_text = value
            else:
                value_text = f"{value:,}"
            
            ax.text(0.5, 0.6, value_text,
                   ha='center', va='center', transform=ax.transAxes,
                   fontsize=28, fontweight='bold', color=color)
            
            # Label
            ax.text(0.5, 0.3, label,
                   ha='center', va='center', transform=ax.transAxes,
                   fontsize=14, color='black', fontweight='bold')
        
        plt.tight_layout()
        return fig