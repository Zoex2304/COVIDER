# ===================================================================
# File: src/application/reports/advanced_analytics_generator.py
# (File baru dibuat berdasarkan permintaan)
# ===================================================================

import logging
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import pandas as pd

class AdvancedAnalyticsGenerator:
    """
    Generate visualizations for advanced analytics like predictions.
    """
    
    def __init__(self, figure_size: tuple = (12, 7)):
        self._figure_size = figure_size
        self._logger = logging.getLogger(self.__class__.__name__)
        plt.switch_backend("Agg")

    def generate_prediction_timeline_chart(
        self, 
        actual_data: pd.Series, 
        predicted_data: pd.Series, 
        country: str
    ) -> Figure:
        """
        Generate a chart comparing actual vs. predicted values.
        """
        self._logger.info(f"Generating prediction chart for {country}")
        
        fig, ax = plt.subplots(figsize=self._figure_size)
        
        ax.plot(actual_data.index, actual_data.values.astype(float), label="Actual Cases", color="#3498db", linewidth=2.5)
        ax.plot(predicted_data.index, predicted_data.values.astype(float), label="Predicted Cases", color="#e74c3c", linestyle="--", linewidth=2.5)
        
        ax.set_title(f"COVID-19 Case Prediction vs. Actual ({country})", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Date", fontsize=12)
        ax.set_ylabel("Confirmed Cases", fontsize=12)
        ax.legend(loc="upper left", fontsize=10)
        ax.grid(True, alpha=0.4, linestyle="--")
        
        fig.autofmt_xdate(rotation=45)
        
        plt.tight_layout()
        return fig

    def generate_feature_importance_chart(
        self, 
        importance_data: pd.Series
    ) -> Figure:
        """
        Generate a bar chart for feature importance.
        """
        self._logger.info("Generating feature importance chart")
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        importance_data_sorted = importance_data.sort_values(ascending=True)
        
        bars = ax.barh(importance_data_sorted.index, importance_data_sorted.values.astype(float), color="#9b59b6", alpha=0.8)
        
        ax.set_title("Model Feature Importance", 
                    fontsize=16, fontweight="bold", pad=20)
        ax.set_xlabel("Importance Score", fontsize=12)
        ax.set_ylabel("Features", fontsize=12)
        ax.grid(True, alpha=0.3, linestyle="--", axis="x")
        
        # Add labels
        for bar in bars:
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, 
                   f'{width:.3f}',
                   ha='left', va='center', fontsize=9)
        
        plt.tight_layout()
        return fig