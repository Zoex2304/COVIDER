# File: src/application/reports/global_report_generator.py

import logging
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from src.domain.services import ReportGenerator
from src.domain.models import GlobalSummary


class GlobalSummaryReportGenerator(ReportGenerator):
    """
    Concrete implementation of ReportGenerator for global COVID-19 summaries.
    
    Single Responsibility: Create visual representations of GlobalSummary data.
    Contains only presentation logic, no data aggregation or I/O.
    """
    
    def __init__(self, figure_size: tuple = (10, 6)):
        self._figure_size = figure_size
        self._logger = logging.getLogger(self.__class__.__name__)
        plt.switch_backend("Agg")
    
    def generate(self, summary: GlobalSummary) -> Figure:
        """
        Generate a bar chart visualizing the global summary.
        
        Args:
            summary: GlobalSummary value object
            
        Returns:
            Matplotlib Figure object
        """
        self._logger.info("Generating global summary report")
        
        try:
            fig = self._create_figure(summary)
            self._logger.info("Report generation complete")
            return fig
        except Exception as e:
            self._logger.error(f"Failed to generate report: {e}", exc_info=True)
            return self._create_error_figure()
    
    def _create_figure(self, summary: GlobalSummary) -> Figure:
        """Create the actual visualization."""
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        # Prepare data
        categories = ["Confirmed", "Deaths", "Recovered"]
        values = [
            summary.total_confirmed,
            summary.total_deaths,
            summary.total_recovered
        ]
        colors = ["#1f77b4", "#d62728", "#2ca02c"]
        
        # Create bars
        bars = ax.bar(categories, values, color=colors)
        
        # Add value labels on bars
        self._add_value_labels(ax, bars)
        
        # Style the chart
        self._style_chart(ax, summary)
        
        plt.tight_layout()
        return fig
    
    def _add_value_labels(self, ax, bars) -> None:
        """Add numeric labels on top of bars."""
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                height,
                f"{int(height):,}",
                ha="center",
                va="bottom"
            )
    
    def _style_chart(self, ax, summary: GlobalSummary) -> None:
        """Apply styling to the chart."""
        ax.set_title(
            f"Global COVID-19 Summary (as of {summary.as_of_date.strftime('%Y-%m-%d')})",
            fontsize=16,
            pad=20
        )
        ax.set_ylabel("Number of Cases", fontsize=12)
        
        # Format y-axis with thousand separators
        y_ticks = ax.get_yticks()
        ax.set_yticks(y_ticks)
        ax.set_yticklabels([f"{int(y):,}" for y in y_ticks])
        
        # Add grid for readability
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
    
    def _create_error_figure(self) -> Figure:
        """Create a placeholder figure for error cases."""
        fig, ax = plt.subplots(figsize=self._figure_size)
        ax.text(
            0.5, 0.5,
            "Error generating report",
            ha="center",
            va="center",
            fontsize=14
        )
        ax.axis("off")
        return fig