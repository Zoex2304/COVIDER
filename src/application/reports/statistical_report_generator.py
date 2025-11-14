# ===================================================================
# File: src/application/reports/statistical_report_generator.py
# ===================================================================

import logging
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import pandas as pd
import numpy as np
from matplotlib.ticker import FuncFormatter
from scipy import stats


class StatisticalReportGenerator:
    """Generate statistical analysis visualizations"""
    
    def __init__(self, figure_size: tuple = (12, 8)):
        self._figure_size = figure_size
        self._logger = logging.getLogger(self.__class__.__name__)
        plt.switch_backend("Agg")
    
    def generate_correlation_scatter(self, data: pd.DataFrame) -> Figure:
        """Generate scatter plot with trend line"""
        self._logger.info("Generating correlation scatter plot")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Get latest data per country
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        
        x = latest["Confirmed"]
        y = latest["Deaths"]
        
        # Create scatter plot
        ax.scatter(x, y, alpha=0.6, s=100, c="#3498db", edgecolors="black", linewidth=0.5)
        
        # Add trend line
        if len(x) > 1:
            z = np.polyfit(x, y, 1)
            p = np.poly1d(z)
            x_line = np.linspace(x.min(), x.max(), 100)
            ax.plot(x_line, p(x_line), "r--", linewidth=2, label=f"Trend: y={z[0]:.3f}x+{z[1]:.1f}")
            
            # Calculate R-squared
            correlation = np.corrcoef(x, y)[0, 1]
            r_squared = correlation ** 2
            ax.text(0.05, 0.95, f'R² = {r_squared:.3f}', 
                   transform=ax.transAxes, fontsize=12, verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        ax.set_title("Deaths vs Confirmed Cases (with Trend Line)", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Confirmed Cases", fontsize=12)
        ax.set_ylabel("Deaths", fontsize=12)
        ax.legend(loc="upper left", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--")
        
        # Format axes - menggunakan FuncFormatter yang sudah diimport
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        
        plt.tight_layout()
        return fig
    
    def generate_distribution_histogram(
        self, 
        data: pd.DataFrame, 
        metric: str = "CFR"
    ) -> Figure:
        """Generate histogram showing distribution"""
        self._logger.info(f"Generating distribution histogram for {metric}")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Get latest data per country
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        values = latest[metric].dropna()
        
        # Create histogram
        n, bins, patches = ax.hist(values, bins=30, color="#9b59b6", 
                                   alpha=0.7, edgecolor="black")
        
        # Add mean and median lines
        mean_val = values.mean()
        median_val = values.median()
        
        ax.axvline(mean_val, color='red', linestyle='--', linewidth=2, 
                  label=f'Mean: {mean_val:.2f}')
        ax.axvline(median_val, color='green', linestyle='--', linewidth=2, 
                  label=f'Median: {median_val:.2f}')
        
        ax.set_title(f"Distribution of {metric} Across Countries", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel(metric, fontsize=12)
        ax.set_ylabel("Number of Countries", fontsize=12)
        ax.legend(loc="upper right", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--", axis="y")
        
        plt.tight_layout()
        return fig
    
    def generate_box_plot(self, data: pd.DataFrame) -> Figure:
        """Generate box plot for multiple metrics"""
        self._logger.info("Generating box plot")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Get latest data per country
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        
        # Prepare data for box plot
        metrics = ["CFR", "RecoveryRate", "ActiveRate"]
        box_data = [latest[m].dropna() for m in metrics if m in latest.columns]
        
        # Create box plot dengan parameter yang benar
        bp = ax.boxplot(box_data, patch_artist=True, notch=True, showmeans=True)
        
        # Set labels untuk x-axis
        ax.set_xticklabels([m for m in metrics if m in latest.columns])
        
        # Color the boxes
        colors = ["#e74c3c", "#2ecc71", "#f39c12"]
        for patch, color in zip(bp['boxes'], colors[:len(bp['boxes'])]):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        
        # Style the plot
        for element in ['whiskers', 'fliers', 'means', 'medians', 'caps']:
            plt.setp(bp[element], color='black', linewidth=1.5)
        
        ax.set_title("Distribution of Key Metrics Across Countries", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_ylabel("Percentage (%)", fontsize=12)
        ax.grid(True, alpha=0.3, linestyle="--", axis="y")
        
        plt.tight_layout()
        return fig
    
    def generate_correlation_heatmap(self, correlation_matrix: pd.DataFrame) -> Figure:
        """Generate correlation heatmap"""
        self._logger.info("Generating correlation heatmap")
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Create heatmap
        im = ax.imshow(correlation_matrix, cmap='RdYlGn', aspect='auto', 
                      vmin=-1, vmax=1)
        
        # Add colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Correlation', fontsize=12)
        
        # Set ticks and labels
        ax.set_xticks(np.arange(len(correlation_matrix.columns)))
        ax.set_yticks(np.arange(len(correlation_matrix.index)))
        ax.set_xticklabels(correlation_matrix.columns, rotation=45, ha='right')
        ax.set_yticklabels(correlation_matrix.index)
        
        # Add correlation values
        for i in range(len(correlation_matrix.index)):
            for j in range(len(correlation_matrix.columns)):
                value = correlation_matrix.iloc[i, j]
                text = ax.text(j, i, f'{value:.2f}',
                             ha="center", va="center", color="black", 
                             fontsize=10, fontweight='bold')
        
        ax.set_title("Correlation Matrix of COVID-19 Metrics", 
                    fontsize=16, fontweight="bold", pad=20)
        
        plt.tight_layout()
        return fig
    
    def generate_outlier_chart(self, data: pd.DataFrame) -> Figure:
        """Generate chart highlighting outliers"""
        self._logger.info("Generating outlier chart")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        countries = data["Country/Region"]
        values = data["Confirmed"]
        is_outlier = data["IsOutlier"]
        
        # Separate outliers and normal
        normal_mask = ~is_outlier
        outlier_mask = is_outlier
        
        # Plot
        ax.scatter(range(len(values[normal_mask])), values[normal_mask], 
                  c='#3498db', s=100, alpha=0.6, label='Normal')
        
        outlier_indices = np.where(outlier_mask)[0]
        ax.scatter(outlier_indices, values[outlier_mask], 
                  c='#e74c3c', s=200, alpha=0.8, marker='^', 
                  edgecolors='black', linewidth=2, label='Outlier')
        
        # Add country labels for outliers
        for idx in outlier_indices:
            ax.annotate(countries.iloc[idx], 
                       (idx, values.iloc[idx]),
                       textcoords="offset points", xytext=(0,10), 
                       ha='center', fontsize=9, fontweight='bold')
        
        ax.set_title("Statistical Outliers in Confirmed Cases", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Country Index", fontsize=12)
        ax.set_ylabel("Confirmed Cases", fontsize=12)
        ax.legend(loc="upper left", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--")
        
        # Format y-axis - menggunakan FuncFormatter yang sudah diimport
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{int(x):,}'))
        
        plt.tight_layout()
        return fig
    
    def generate_rate_comparison_chart(self, data: pd.DataFrame) -> Figure:
        """Generate chart comparing CFR and Recovery Rate"""
        self._logger.info("Generating rate comparison chart")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Get top countries by cases
        top_countries = data.nlargest(15, "Confirmed")
        
        x = np.arange(len(top_countries))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, top_countries["CFR"], width, 
                      label='CFR', color='#e74c3c', alpha=0.8)
        bars2 = ax.bar(x + width/2, top_countries["RecoveryRate"], width, 
                      label='Recovery Rate', color='#2ecc71', alpha=0.8)
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2, height,
                       f'{height:.1f}%',
                       ha='center', va='bottom', fontsize=8)
        
        ax.set_title("Case Fatality Rate vs Recovery Rate (Top 15 Countries)", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Country", fontsize=12)
        ax.set_ylabel("Rate (%)", fontsize=12)
        ax.set_xticks(x)
        ax.set_xticklabels(top_countries["Country/Region"], rotation=45, ha='right')
        ax.legend(loc="upper right", fontsize=10)
        ax.grid(True, alpha=0.3, linestyle="--", axis="y")
        
        plt.tight_layout()
        return fig