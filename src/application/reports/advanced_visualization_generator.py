# ===================================================================
# File: src/application/reports/advanced_visualization_generator.py
# Advanced visualization techniques for deep insights
# ===================================================================

import logging
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.figure import Figure
from typing import List, Dict


class AdvancedVisualizationGenerator:
    """
    Generates advanced visualizations for COVID-19 data analysis.
    
    Responsibility: Create sophisticated charts including network graphs,
    heatmaps, 3D plots, and interactive-ready data visualizations.
    """
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
        sns.set_style("whitegrid")
        plt.rcParams['figure.facecolor'] = 'white'
    
    def generate_anomaly_detection_plot(
        self,
        anomaly_data: pd.DataFrame,
        metric: str = "Confirmed"
    ) -> Figure:
        """
        Visualize anomaly detection results with scatter plot.
        
        Args:
            anomaly_data: DataFrame with anomaly scores
            metric: Metric analyzed
            
        Returns:
            Matplotlib Figure
        """
        self._logger.info("Generating anomaly detection plot")
        
        # Reset index to ensure clean row iteration
        anomaly_data = anomaly_data.reset_index(drop=True)
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Separate normal and anomalous points
        normal = anomaly_data[~anomaly_data["IsAnomaly"]]
        anomalies = anomaly_data[anomaly_data["IsAnomaly"]]
        
        # Plot normal points - FIX: Avoid RGBA interpretation when array length is 3 or 4
        if len(normal) > 0:
            anomaly_scores = np.asarray(normal["AnomalyScore"], dtype=float)
            
            # When there are exactly 3 or 4 points, matplotlib interprets the array as RGB/RGBA
            # To avoid this, we use a single color instead of colormap for these edge cases
            if len(anomaly_scores) in [3, 4]:
                # Use single color for edge cases
                scatter_normal = ax.scatter(
                    normal[metric],
                    normal["Deaths"],
                    color="steelblue",  # Single color instead of colormap
                    s=100,
                    alpha=0.6,
                    label="Normal",
                    edgecolors='black',
                    linewidths=0.5
                )
            else:
                # Use colormap for other cases
                from matplotlib.colors import Normalize
                norm = Normalize(
                    vmin=anomaly_data["AnomalyScore"].min(),
                    vmax=anomaly_data["AnomalyScore"].max()
                )
                
                scatter_normal = ax.scatter(
                    normal[metric],
                    normal["Deaths"],
                    c=anomaly_scores,
                    cmap="Blues",
                    norm=norm,
                    s=100,
                    alpha=0.6,
                    label="Normal",
                    edgecolors='black',
                    linewidths=0.5
                )
                # Add colorbar only when using colormap
                plt.colorbar(scatter_normal, ax=ax, label="Anomaly Score")
        
        # Plot anomalies
        if len(anomalies) > 0:
            ax.scatter(
                anomalies[metric],
                anomalies["Deaths"],
                color="red",  # Use 'color' instead of 'c' for single color
                s=200,
                marker="X",
                edgecolors="black",
                linewidths=2,
                label="Anomaly",
                alpha=0.8
            )
            
            # Annotate anomalies - FIX: Extract scalar values explicitly
            for idx in anomalies.index:
                country = anomalies.loc[idx, "Country/Region"]
                x_val = float(anomalies.loc[idx, metric])
                y_val = float(anomalies.loc[idx, "Deaths"])
                
                ax.annotate(
                    country,
                    xy=(x_val, y_val),
                    xytext=(10, 10),
                    textcoords="offset points",
                    fontsize=9,
                    bbox=dict(boxstyle="round,pad=0.3", fc="yellow", alpha=0.7),
                    arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0")
                )
        
        ax.set_xlabel(f"{metric} Cases", fontsize=12, fontweight="bold")
        ax.set_ylabel("Deaths", fontsize=12, fontweight="bold")
        ax.set_title(f"Anomaly Detection: {metric} vs Deaths", fontsize=14, fontweight="bold")
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Log scale for better visibility
        ax.set_xscale("log")
        ax.set_yscale("log")
        
        plt.tight_layout()
        return fig
    
    def generate_epidemic_waves_plot(
        self,
        wave_data: pd.DataFrame,
        country: str
    ) -> Figure:
        """
        Visualize epidemic waves with peaks and troughs.
        
        Args:
            wave_data: DataFrame with wave detection results
            country: Country name
            
        Returns:
            Matplotlib Figure
        """
        self._logger.info(f"Generating epidemic waves plot for {country}")
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 10), sharex=True)
        
        # Plot 1: Daily cases with moving average
        ax1.bar(
            wave_data["Date"],
            wave_data["DailyCases"],
            alpha=0.3,
            color="steelblue",
            label="Daily Cases"
        )
        
        ax1.plot(
            wave_data["Date"],
            wave_data["MovingAverage"],
            color="darkblue",
            linewidth=3,
            label="7-Day Moving Average"
        )
        
        # Mark peaks (wave crests)
        peaks = wave_data[wave_data["IsPeak"]]
        ax1.scatter(
            peaks["Date"],
            peaks["MovingAverage"],
            color="red",
            s=200,
            marker="^",
            label="Wave Peaks",
            zorder=5,
            edgecolors="black",
            linewidths=2
        )
        
        # Mark troughs (wave valleys)
        troughs = wave_data[wave_data["IsTrough"]]
        ax1.scatter(
            troughs["Date"],
            troughs["MovingAverage"],
            color="green",
            s=200,
            marker="v",
            label="Wave Troughs",
            zorder=5,
            edgecolors="black",
            linewidths=2
        )
        
        ax1.set_ylabel("Daily Cases", fontsize=12, fontweight="bold")
        ax1.set_title(f"Epidemic Waves Analysis: {country}", fontsize=14, fontweight="bold")
        ax1.legend(loc="upper left")
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Cumulative view with wave regions
        cumulative = wave_data["DailyCases"].cumsum()
        ax2.fill_between(
            wave_data["Date"],
            cumulative,
            alpha=0.3,
            color="steelblue",
            label="Cumulative Cases"
        )
        
        ax2.plot(
            wave_data["Date"],
            cumulative,
            color="darkblue",
            linewidth=2
        )
        
        # Shade wave periods
        peak_dates = peaks["Date"].values
        for i in range(len(peak_dates) - 1):
            ax2.axvspan(
                peak_dates[i],
                peak_dates[i + 1],
                alpha=0.2,
                color="orange",
                label="Wave Period" if i == 0 else ""
            )
        
        ax2.set_xlabel("Date", fontsize=12, fontweight="bold")
        ax2.set_ylabel("Cumulative Cases", fontsize=12, fontweight="bold")
        ax2.set_title("Cumulative Impact", fontsize=12, fontweight="bold")
        ax2.legend(loc="upper left")
        ax2.grid(True, alpha=0.3)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        return fig
    
    def generate_rt_plot(
        self,
        rt_data: pd.DataFrame,
        country: str
    ) -> Figure:
        """
        Visualize effective reproduction number (R_t) over time.
        
        Args:
            rt_data: DataFrame with R_t calculations
            country: Country name
            
        Returns:
            Matplotlib Figure
        """
        self._logger.info(f"Generating R_t plot for {country}")
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 10), sharex=True)
        
        # Plot 1: R_t over time
        ax1.plot(
            rt_data["Date"],
            rt_data["R_t_Smoothed"],
            color="darkred",
            linewidth=3,
            label="R_t (Smoothed)"
        )
        
        # Critical threshold at R_t = 1
        ax1.axhline(y=1, color="black", linestyle="--", linewidth=2, label="Critical Threshold (R_t=1)")
        
        # Color regions
        ax1.fill_between(
            rt_data["Date"],
            1,
            rt_data["R_t_Smoothed"],
            where=(rt_data["R_t_Smoothed"] > 1),
            alpha=0.3,
            color="red",
            label="Growing Epidemic (R_t > 1)"
        )
        
        ax1.fill_between(
            rt_data["Date"],
            rt_data["R_t_Smoothed"],
            1,
            where=(rt_data["R_t_Smoothed"] <= 1),
            alpha=0.3,
            color="green",
            label="Declining Epidemic (R_t < 1)"
        )
        
        ax1.set_ylabel("Reproduction Number (R_t)", fontsize=12, fontweight="bold")
        ax1.set_title(f"Effective Reproduction Number: {country}", fontsize=14, fontweight="bold")
        ax1.legend(loc="upper right")
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim(0, max(3, rt_data["R_t_Smoothed"].max() * 1.1))
        
        # Plot 2: Confirmed cases (logarithmic scale)
        ax2.semilogy(
            rt_data["Date"],
            rt_data["Confirmed"],
            color="steelblue",
            linewidth=2,
            label="Confirmed Cases (log scale)"
        )
        
        ax2.set_xlabel("Date", fontsize=12, fontweight="bold")
        ax2.set_ylabel("Confirmed Cases (log)", fontsize=12, fontweight="bold")
        ax2.set_title("Case Growth", fontsize=12, fontweight="bold")
        ax2.legend()
        ax2.grid(True, alpha=0.3, which="both")
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        return fig
    
    def generate_cluster_plot(
        self,
        cluster_data: Dict
    ) -> Figure:
        """
        Visualize country clusters using 2D projection.
        
        Args:
            cluster_data: Dict with cluster information
            
        Returns:
            Matplotlib Figure
        """
        self._logger.info("Generating cluster visualization")
        
        df = pd.DataFrame(cluster_data["country_assignments"])
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8))
        
        # Plot 1: Confirmed vs CFR colored by cluster
        scatter = ax1.scatter(
            df["Confirmed"],
            df["CFR"],
            c=df["Cluster"].values,
            cmap="tab10",
            s=200,
            alpha=0.6,
            edgecolors="black",
            linewidths=1
        )
        
        # Annotate top countries
        top_countries = df.nlargest(10, "Confirmed")
        for _, row in top_countries.iterrows():
            ax1.annotate(
                row["Country"],
                xy=(row["Confirmed"], row["CFR"]),
                xytext=(10, 5),
                textcoords="offset points",
                fontsize=8,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.7)
            )
        
        ax1.set_xlabel("Confirmed Cases", fontsize=12, fontweight="bold")
        ax1.set_ylabel("Case Fatality Rate (%)", fontsize=12, fontweight="bold")
        ax1.set_title("Country Clusters: Cases vs Mortality", fontsize=14, fontweight="bold")
        ax1.set_xscale("log")
        ax1.grid(True, alpha=0.3)
        plt.colorbar(scatter, ax=ax1, label="Cluster ID")
        
        # Plot 2: Recovery Rate vs Deaths colored by cluster
        scatter2 = ax2.scatter(
            df["Deaths"],
            df["RecoveryRate"],
            c=df["Cluster"].values,
            cmap="tab10",
            s=200,
            alpha=0.6,
            edgecolors="black",
            linewidths=1
        )
        
        ax2.set_xlabel("Deaths", fontsize=12, fontweight="bold")
        ax2.set_ylabel("Recovery Rate (%)", fontsize=12, fontweight="bold")
        ax2.set_title("Country Clusters: Deaths vs Recovery", fontsize=14, fontweight="bold")
        ax2.set_xscale("log")
        ax2.grid(True, alpha=0.3)
        plt.colorbar(scatter2, ax=ax2, label="Cluster ID")
        
        plt.tight_layout()
        return fig
    
    def generate_correlation_heatmap_advanced(
        self,
        data: pd.DataFrame,
        countries: List[str]
    ) -> Figure:
        """
        Generate advanced correlation heatmap with hierarchical clustering.
        
        Args:
            data: COVID-19 DataFrame
            countries: List of countries to analyze
            
        Returns:
            Matplotlib Figure
        """
        self._logger.info("Generating advanced correlation heatmap")
        
        # Create pivot table
        pivot = data[data["Country/Region"].isin(countries)].pivot_table(
            index="ObservationDate",
            columns="Country/Region",
            values="Confirmed",
            aggfunc="sum"
        ).fillna(0)
        
        # Calculate correlation
        corr = pivot.corr()
        
        # Use seaborn's clustermap for hierarchical clustering
        # Note: clustermap creates its own figure, so we don't create one beforehand
        g = sns.clustermap(
            corr,
            cmap="RdYlBu_r",
            center=0,
            annot=True,
            fmt=".2f",
            linewidths=0.5,
            cbar_kws={"label": "Correlation Coefficient"},
            figsize=(14, 12)
        )
        
        g.fig.suptitle(
            "Hierarchical Clustering of Country Case Trends",
            fontsize=16,
            fontweight="bold",
            y=0.98
        )
        
        return g.fig
    
    def generate_lag_correlation_plot(
        self,
        lag_data: pd.DataFrame,
        country1: str,
        country2: str
    ) -> Figure:
        """
        Visualize time-lagged cross-correlation.
        
        Args:
            lag_data: DataFrame with lag correlations
            country1: First country
            country2: Second country
            
        Returns:
            Matplotlib Figure
        """
        self._logger.info(f"Generating lag correlation plot: {country1} vs {country2}")
        
        fig, ax = plt.subplots(figsize=(14, 6))
        
        # Plot correlation vs lag
        ax.bar(
            lag_data["Lag"],
            lag_data["Correlation"],
            color=["red" if c > 0 else "blue" for c in lag_data["Correlation"]],
            alpha=0.7,
            edgecolor="black"
        )
        
        ax.axhline(y=0, color="black", linestyle="-", linewidth=1)
        ax.axvline(x=0, color="green", linestyle="--", linewidth=2, label="No Lag")
        
        # Mark maximum correlation
        max_corr_idx = lag_data["Correlation"].abs().idxmax()
        max_lag = lag_data.loc[max_corr_idx, "Lag"]
        max_corr = lag_data.loc[max_corr_idx, "Correlation"]
        
        ax.scatter(
            [max_lag],
            [max_corr],
            color="gold",
            s=300,
            marker="*",
            edgecolors="black",
            linewidths=2,
            zorder=5,
            label=f"Max Correlation (lag={max_lag})"
        )
        
        ax.set_xlabel("Lag (days)", fontsize=12, fontweight="bold")
        ax.set_ylabel("Correlation Coefficient", fontsize=12, fontweight="bold")
        ax.set_title(
            f"Time-Lagged Cross-Correlation: {country1} vs {country2}",
            fontsize=14,
            fontweight="bold"
        )
        ax.legend()
        ax.grid(True, alpha=0.3, axis="y")
        
        plt.tight_layout()
        return fig
    
    def generate_resilience_ranking_plot(
        self,
        resilience_data: pd.DataFrame,
        top_n: int = 20
    ) -> Figure:
        """
        Visualize epidemic resilience ranking.
        
        Args:
            resilience_data: DataFrame with resilience scores
            top_n: Number of countries to show
            
        Returns:
            Matplotlib Figure
        """
        self._logger.info("Generating resilience ranking plot")
        
        top_countries = resilience_data.head(top_n)
        
        fig, ax = plt.subplots(figsize=(12, 10))
        
        # Create horizontal bar chart
        colors = plt.cm.RdYlGn(top_countries["ResilienceIndex"] / 100)
        
        bars = ax.barh(
            top_countries["Country/Region"],
            top_countries["ResilienceIndex"],
            color=colors,
            edgecolor="black",
            linewidth=1
        )
        
        # Add value labels
        for i, (idx, row) in enumerate(top_countries.iterrows()):
            ax.text(
                row["ResilienceIndex"] + 1,
                i,
                f'{row["ResilienceIndex"]:.1f}',
                va="center",
                fontweight="bold"
            )
        
        ax.set_xlabel("Resilience Index (0-100)", fontsize=12, fontweight="bold")
        ax.set_title(
            f"Top {top_n} Countries by Epidemic Resilience",
            fontsize=14,
            fontweight="bold"
        )
        ax.invert_yaxis()
        ax.grid(True, alpha=0.3, axis="x")
        
        plt.tight_layout()
        return fig