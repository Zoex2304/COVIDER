# ===================================================================
# File: src/application/services/advanced_analytics_service.py
# Service for advanced analytics operations
# ===================================================================

import logging
from src.domain.repositories import DataSourceRepository
from src.application.aggregators.advanced_analytics_aggregator import AdvancedAnalyticsAggregator
from src.application.reports.advanced_visualization_generator import AdvancedVisualizationGenerator
from matplotlib.figure import Figure


class AdvancedAnalyticsService:
    """
    Service for advanced statistical analysis and visualizations.
    
    Responsibility: Orchestrate advanced analytics operations between
    aggregators, generators, and repositories.
    """
    
    def __init__(self, source_repository: DataSourceRepository):
        self._source_repository = source_repository
        self._aggregator = AdvancedAnalyticsAggregator()
        self._generator = AdvancedVisualizationGenerator()
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def detect_anomalies(self, data_id: str, metric: str = "Confirmed"):
        """Detect and visualize anomalies."""
        self._logger.info(f"Detecting anomalies for {metric}")
        data = self._source_repository.load_processed_data(data_id)
        return self._aggregator.detect_anomalies_isolation_forest(data, metric)
    
    def analyze_epidemic_waves(self, data_id: str, country: str):
        """Analyze epidemic waves for a country."""
        self._logger.info(f"Analyzing epidemic waves for {country}")
        data = self._source_repository.load_processed_data(data_id)
        return self._aggregator.calculate_epidemic_waves(data, country)
    
    def calculate_reproduction_number(self, data_id: str, country: str):
        """Calculate R_t for a country."""
        self._logger.info(f"Calculating R_t for {country}")
        data = self._source_repository.load_processed_data(data_id)
        return self._aggregator.calculate_reproduction_number(data, country)
    
    def perform_clustering(self, data_id: str, n_clusters: int = 5):
        """Cluster countries by epidemic characteristics."""
        self._logger.info(f"Performing clustering with {n_clusters} clusters")
        data = self._source_repository.load_processed_data(data_id)
        return self._aggregator.perform_clustering_analysis(data, n_clusters)
    
    def build_correlation_network(self, data_id: str, threshold: float = 0.7):
        """Build correlation network between countries."""
        self._logger.info("Building correlation network")
        data = self._source_repository.load_processed_data(data_id)
        return self._aggregator.calculate_correlation_network(data, threshold)
    
    def calculate_lag_correlation(
        self,
        data_id: str,
        country1: str,
        country2: str,
        max_lag: int = 30
    ):
        """Calculate time-lagged correlation."""
        self._logger.info(f"Calculating lag correlation: {country1} vs {country2}")
        data = self._source_repository.load_processed_data(data_id)
        return self._aggregator.calculate_lag_correlation(data, country1, country2, max_lag)
    
    def calculate_resilience(self, data_id: str):
        """Calculate epidemic resilience index."""
        self._logger.info("Calculating resilience index")
        data = self._source_repository.load_processed_data(data_id)
        return self._aggregator.calculate_resilience_index(data)
    
    # Visualization methods
    def generate_anomaly_plot(self, data_id: str, metric: str = "Confirmed") -> Figure:
        """Generate anomaly detection plot."""
        anomaly_data = self.detect_anomalies(data_id, metric)
        return self._generator.generate_anomaly_detection_plot(anomaly_data, metric)
    
    def generate_waves_plot(self, data_id: str, country: str) -> Figure:
        """Generate epidemic waves plot."""
        wave_data = self.analyze_epidemic_waves(data_id, country)
        return self._generator.generate_epidemic_waves_plot(wave_data, country)
    
    def generate_rt_plot(self, data_id: str, country: str) -> Figure:
        """Generate R_t plot."""
        rt_data = self.calculate_reproduction_number(data_id, country)
        return self._generator.generate_rt_plot(rt_data, country)
    
    def generate_cluster_plot(self, data_id: str, n_clusters: int = 5) -> Figure:
        """Generate cluster visualization."""
        cluster_data = self.perform_clustering(data_id, n_clusters)
        return self._generator.generate_cluster_plot(cluster_data)
    
    def generate_lag_correlation_plot(
        self,
        data_id: str,
        country1: str,
        country2: str
    ) -> Figure:
        """Generate lag correlation plot."""
        lag_data = self.calculate_lag_correlation(data_id, country1, country2)
        return self._generator.generate_lag_correlation_plot(lag_data, country1, country2)
    
    def generate_resilience_plot(self, data_id: str, top_n: int = 20) -> Figure:
        """Generate resilience ranking plot."""
        resilience_data = self.calculate_resilience(data_id)
        return self._generator.generate_resilience_ranking_plot(resilience_data, top_n)


