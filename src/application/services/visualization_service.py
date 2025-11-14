# ===================================================================
# File: src/application/services/visualization_service.py
# ===================================================================

import logging
from pathlib import Path
from matplotlib.figure import Figure
from src.domain.repositories import DataSourceRepository


class VisualizationService:
    """Service for generating visualizations"""
    
    def __init__(
        self, 
        source_repository: DataSourceRepository,
        persistence_repository
    ):
        self._source_repo = source_repository
        self._persistence_repo = persistence_repository
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def generate_time_series_chart(
        self, 
        data_id: str, 
        report_id: str
    ) -> Path:
        """Generate time series visualization"""
        self._logger.info("Generating time series chart")
        
        from src.application.services.time_series_service import TimeSeriesService
        from src.application.reports.time_series_report_generator import TimeSeriesReportGenerator
        
        ts_service = TimeSeriesService(self._source_repo)
        timeline = ts_service.get_global_timeline(data_id)
        
        generator = TimeSeriesReportGenerator()
        figure = generator.generate_global_timeline(timeline)
        
        return self._persistence_repo.save_report_image(figure, report_id)
    
    def generate_geographical_chart(
        self, 
        data_id: str, 
        report_id: str,
        n: int = 20
    ) -> Path:
        """Generate geographical visualization"""
        self._logger.info("Generating geographical chart")
        
        from src.application.services.geographical_service import GeographicalService
        from src.application.reports.geographical_report_generator import GeographicalReportGenerator
        
        geo_service = GeographicalService(self._source_repo)
        countries = geo_service.get_top_countries(data_id, n=n)
        
        generator = GeographicalReportGenerator()
        figure = generator.generate_top_countries_chart(countries, n=n)
        
        return self._persistence_repo.save_report_image(figure, report_id)
    
    def generate_dashboard(
        self, 
        data_id: str, 
        report_id: str
    ) -> Path:
        """Generate comprehensive dashboard"""
        self._logger.info("Generating dashboard")
        
        from src.application.services.time_series_service import TimeSeriesService
        from src.application.services.geographical_service import GeographicalService
        from src.application.services.statistics_service import StatisticsService
        from src.application.reports.dashboard_report_generator import DashboardReportGenerator
        
        ts_service = TimeSeriesService(self._source_repo)
        geo_service = GeographicalService(self._source_repo)
        stats_service = StatisticsService(self._source_repo)
        
        daily_data = ts_service.get_global_timeline(data_id)
        country_data = geo_service.get_countries_summary(data_id)
        metrics = stats_service.get_global_metrics(data_id)
        
        generator = DashboardReportGenerator()
        figure = generator.generate_comprehensive_dashboard(
            daily_data, country_data, metrics
        )
        
        return self._persistence_repo.save_report_image(figure, report_id)