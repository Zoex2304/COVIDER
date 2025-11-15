# ===================================================================
# File: src/application/aggregators/advanced_analytics_aggregator.py
# Advanced statistical and analytical aggregations
# ===================================================================

import logging
import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, Tuple, List, Any, Union, Optional
from pandas import Timedelta


class AdvancedAnalyticsAggregator:
    """
    Performs advanced statistical analysis and data mining operations.
    
    Responsibility: Complex analytical computations including clustering,
    anomaly detection, trend analysis, and statistical inference.
    Each method returns clean, well-structured DataFrames with proper indices.
    """
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def detect_anomalies_isolation_forest(
        self,
        data: pd.DataFrame,
        metric: str = "Confirmed",
        contamination: float = 0.05
    ) -> pd.DataFrame:
        """
        Detect anomalies using Isolation Forest algorithm.
        
        Args:
            data: COVID-19 DataFrame
            metric: Metric to analyze
            contamination: Expected proportion of outliers (default 5%)
            
        Returns:
            DataFrame with anomaly scores and labels (clean index)
        """
        from sklearn.ensemble import IsolationForest
        
        self._logger.info(f"Detecting anomalies in {metric} using Isolation Forest")
        
        # Get latest per country - FIX: Reset index to ensure clean DataFrame
        latest = (data.sort_values("ObservationDate")
                     .groupby("Country/Region", as_index=False)
                     .tail(1)
                     .reset_index(drop=True))
        
        # Prepare features for anomaly detection
        features = latest[[metric, "Deaths", "Recovered"]].fillna(0)
        
        # Train Isolation Forest
        iso_forest = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )
        
        anomaly_labels = iso_forest.fit_predict(features)
        anomaly_scores = iso_forest.score_samples(features)
        
        # Build result columns ensuring no duplicates
        result_columns = ["Country/Region", metric, "Deaths", "Recovered"]
        # Remove duplicates while preserving order
        seen = set()
        unique_columns = []
        for col in result_columns:
            if col not in seen:
                seen.add(col)
                unique_columns.append(col)
        
        result = latest[unique_columns].copy()
        result["AnomalyScore"] = anomaly_scores
        result["IsAnomaly"] = (anomaly_labels == -1)
        
        # Sort by anomaly score (most anomalous first)
        # FIX: Reset index again after sorting to maintain clean sequential index
        result = result.sort_values("AnomalyScore").reset_index(drop=True)
        
        return result
    
    def calculate_epidemic_waves(
        self,
        data: pd.DataFrame,
        country: str,
        window: int = 7
    ) -> pd.DataFrame:
        """
        Identify epidemic waves using peak detection on moving averages.
        
        Args:
            data: COVID-19 DataFrame
            country: Country name
            window: Moving average window
            
        Returns:
            DataFrame with wave identification (clean index)
        """
        from scipy.signal import find_peaks
        
        self._logger.info(f"Identifying epidemic waves for {country}")
        
        country_data = data[data["Country/Region"] == country].copy()
        country_data = country_data.sort_values("ObservationDate").reset_index(drop=True)
        
        # Calculate daily cases from cumulative if DailyConfirmed doesn't exist
        if "DailyConfirmed" in country_data.columns:
            daily_cases = country_data.groupby("ObservationDate")["DailyConfirmed"].sum()
        else:
            # Calculate daily change from cumulative Confirmed
            cumulative = country_data.groupby("ObservationDate")["Confirmed"].sum()
            daily_cases = cumulative.diff().fillna(0)
            # Ensure non-negative (sometimes data corrections cause negative deltas)
            daily_cases = daily_cases.clip(lower=0)
        
        ma = daily_cases.rolling(window=window, center=True).mean()
        
        # Convert to numeric values for peak detection
        ma_values = ma.fillna(0).values.astype(float)
        
        # Adaptive peak detection parameters
        # Use 20th percentile of std as minimum prominence to catch smaller waves
        # while filtering out noise
        min_prominence = max(ma_values.std() * 0.2, ma_values.mean() * 0.1)
        
        # Find peaks (wave peaks)
        # Reduced distance from 14 to 21 days for better wave separation
        peaks, properties = find_peaks(
            ma_values,
            prominence=min_prominence,
            distance=21,  # At least 3 weeks between peaks
            height=ma_values.mean() * 0.5  # Peak must be above 50% of mean
        )
        
        # Find troughs (wave troughs)
        troughs, _ = find_peaks(
            -ma_values,
            prominence=min_prominence,
            distance=21
        )
        
        result = pd.DataFrame({
            "Date": ma.index,
            "DailyCases": daily_cases.values,
            "MovingAverage": ma.values,
            "IsPeak": [i in peaks for i in range(len(ma))],
            "IsTrough": [i in troughs for i in range(len(ma))]
        }).reset_index(drop=True)
        
        return result
    
    def calculate_reproduction_number(
        self,
        data: pd.DataFrame,
        country: str,
        serial_interval: int = 7
    ) -> pd.DataFrame:
        """
        Estimate effective reproduction number (R_t) using exponential growth method.
        
        Args:
            data: COVID-19 DataFrame
            country: Country name
            serial_interval: Serial interval in days (time between infections)
            
        Returns:
            DataFrame with R_t estimates (clean index)
        """
        self._logger.info(f"Calculating R_t for {country}")
        
        country_data = data[data["Country/Region"] == country].copy()
        timeline = country_data.groupby("ObservationDate")["Confirmed"].sum()
        
        # Ensure numeric values
        timeline_numeric = pd.to_numeric(timeline, errors='coerce').fillna(0)
        
        # Calculate growth rate
        shifted = timeline_numeric.shift(serial_interval)
        # Avoid division by zero and log of zero
        valid_mask = (shifted > 0) & (timeline_numeric > 0)
        growth_rate = np.zeros_like(timeline_numeric)
        
        growth_rate[valid_mask] = np.log(
            timeline_numeric[valid_mask] / shifted[valid_mask]
        ) / serial_interval
        
        # R_t = 1 + (growth_rate * serial_interval)
        rt = 1 + (growth_rate * serial_interval)
        
        result = pd.DataFrame({
            "Date": timeline.index,
            "Confirmed": timeline_numeric.values,
            "R_t": rt,
            "GrowthRate": growth_rate
        }).reset_index(drop=True)
        
        # Smooth R_t with moving average
        result["R_t_Smoothed"] = result["R_t"].rolling(window=7, center=True).mean()
        
        return result.dropna().reset_index(drop=True)
    
    def perform_clustering_analysis(
        self,
        data: pd.DataFrame,
        n_clusters: int = 5
    ) -> Dict[str, Any]:
        """
        Cluster countries based on epidemic characteristics using K-Means.
        
        Args:
            data: COVID-19 DataFrame
            n_clusters: Number of clusters
            
        Returns:
            Dict with cluster assignments and characteristics
        """
        from sklearn.cluster import KMeans
        from sklearn.preprocessing import StandardScaler
        
        self._logger.info(f"Performing K-Means clustering with {n_clusters} clusters")
        
        # Get latest per country - FIX: Reset index for clean DataFrame
        latest = (data.sort_values("ObservationDate")
                     .groupby("Country/Region", as_index=False)
                     .tail(1)
                     .reset_index(drop=True))
        
        # Select features for clustering and ensure they are numeric
        numeric_features = latest[["Confirmed", "Deaths", "Recovered", "CFR", "RecoveryRate"]].copy()
        
        # Convert to numeric, coercing errors to NaN, then fill with 0
        for col in numeric_features.columns:
            numeric_features[col] = pd.to_numeric(numeric_features[col], errors='coerce').fillna(0)
        
        features = numeric_features
        countries = latest["Country/Region"].values
        
        # Normalize features
        scaler = StandardScaler()
        features_scaled = scaler.fit_transform(features)
        
        # Perform K-Means clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(features_scaled)
        
        # Create result DataFrame with clean index
        result_df = pd.DataFrame({
            "Country": countries,
            "Cluster": cluster_labels,
            "Confirmed": features["Confirmed"].values,
            "Deaths": features["Deaths"].values,
            "CFR": features["CFR"].values,
            "RecoveryRate": features["RecoveryRate"].values
        }).reset_index(drop=True)
        
        # Calculate cluster centers in original scale
        cluster_centers = scaler.inverse_transform(kmeans.cluster_centers_)
        
        cluster_info = []
        for i in range(n_clusters):
            cluster_countries = result_df[result_df["Cluster"] == i]["Country"].tolist()
            cluster_info.append({
                "cluster_id": int(i),
                "num_countries": len(cluster_countries),
                "avg_confirmed": float(cluster_centers[i][0]),
                "avg_deaths": float(cluster_centers[i][1]),
                "avg_cfr": float(cluster_centers[i][3]),
                "countries": cluster_countries[:10]  # Top 10 for brevity
            })
        
        return {
            "clusters": cluster_info,
            "country_assignments": result_df.to_dict(orient="records"),
            "inertia": float(kmeans.inertia_)
        }
    
    def calculate_correlation_network(
        self,
        data: pd.DataFrame,
        threshold: float = 0.7
    ) -> Dict[str, Any]:
        """
        Build correlation network between countries based on case trends.
        
        Args:
            data: COVID-19 DataFrame
            threshold: Correlation threshold for edge creation
            
        Returns:
            Dict with nodes and edges for network visualization
        """
        self._logger.info("Building correlation network")
        
        # Create time series matrix (countries × dates)
        pivot = data.pivot_table(
            index="ObservationDate",
            columns="Country/Region",
            values="Confirmed",
            aggfunc="sum"
        ).fillna(0)
        
        # Ensure all values are numeric
        pivot = pivot.apply(pd.to_numeric, errors='coerce').fillna(0)
        
        # Calculate correlation matrix
        corr_matrix = pivot.corr()
        
        # Build network edges
        edges = []
        for i, country1 in enumerate(corr_matrix.columns):
            for j, country2 in enumerate(corr_matrix.columns):
                if i < j:  # Avoid duplicates
                    correlation_val = corr_matrix.iloc[i, j]
                    # Safe type handling for correlation value
                    correlation_float = self._safe_convert_to_float(correlation_val)
                    
                    if pd.notna(correlation_float) and abs(correlation_float) >= threshold:
                        edges.append({
                            "source": country1,
                            "target": country2,
                            "weight": correlation_float
                        })
        
        # Get node statistics
        nodes = []
        for country in corr_matrix.columns:
            latest_cases = pivot[country].iloc[-1] if len(pivot) > 0 else 0
            degree = sum(1 for edge in edges if edge["source"] == country or edge["target"] == country)
            nodes.append({
                "id": country,
                "cases": float(latest_cases),
                "degree": degree
            })
        
        return {
            "nodes": nodes,
            "edges": edges,
            "threshold": threshold
        }
    
    def detect_change_points(
        self,
        data: pd.DataFrame,
        country: str,
        penalty: float = 10.0
    ) -> pd.DataFrame:
        """
        Detect change points in epidemic trends using PELT algorithm.
        
        Args:
            data: COVID-19 DataFrame
            country: Country name
            penalty: Penalty for adding change points (higher = fewer changes)
            
        Returns:
            DataFrame with change point locations (clean index)
        """
        try:
            import ruptures as rpt
        except ImportError:
            self._logger.warning("ruptures library not available, skipping change point detection")
            return pd.DataFrame()
        
        self._logger.info(f"Detecting change points for {country}")
        
        country_data = data[data["Country/Region"] == country].copy()
        timeline = country_data.groupby("ObservationDate")["Confirmed"].sum()
        
        # Ensure numeric values
        timeline_numeric = pd.to_numeric(timeline, errors='coerce').fillna(0)
        
        # Use PELT algorithm for change point detection
        signal_values = timeline_numeric.values.astype(float)
        
        if len(signal_values) < 2:
            return pd.DataFrame()
            
        try:
            # Reshape using numpy's reshape method
            signal_2d = signal_values.reshape(-1, 1)
            algo = rpt.Pelt(model="rbf").fit(signal_2d)
            change_points = algo.predict(pen=penalty)
            
            # Convert to list of indices
            change_point_indices = list(change_points[:-1])  # Last point is end of signal
            
            result = pd.DataFrame({
                "Date": timeline.index,
                "Confirmed": timeline_numeric.values,
                "IsChangePoint": [i in change_point_indices for i in range(len(timeline))]
            }).reset_index(drop=True)
            
            return result
        except Exception as e:
            self._logger.error(f"Error in change point detection: {e}")
            return pd.DataFrame()
    
    def calculate_lag_correlation(
        self,
        data: pd.DataFrame,
        country1: str,
        country2: str,
        max_lag: int = 30
    ) -> pd.DataFrame:
        """
        Calculate time-lagged cross-correlation between two countries.
        
        Args:
            data: COVID-19 DataFrame
            country1: First country
            country2: Second country
            max_lag: Maximum lag in days
            
        Returns:
            DataFrame with correlation at each lag (clean index)
        """
        self._logger.info(f"Calculating lag correlation: {country1} vs {country2}")
        
        # Get time series for both countries
        # Check if DailyConfirmed exists, otherwise calculate from cumulative
        if "DailyConfirmed" in data.columns:
            ts1 = data[data["Country/Region"] == country1].groupby("ObservationDate")["DailyConfirmed"].sum()
            ts2 = data[data["Country/Region"] == country2].groupby("ObservationDate")["DailyConfirmed"].sum()
        else:
            # Calculate daily change from cumulative Confirmed
            c1_data = data[data["Country/Region"] == country1].groupby("ObservationDate")["Confirmed"].sum()
            c2_data = data[data["Country/Region"] == country2].groupby("ObservationDate")["Confirmed"].sum()
            
            ts1 = c1_data.diff().fillna(0).clip(lower=0)
            ts2 = c2_data.diff().fillna(0).clip(lower=0)
        
        # Ensure numeric values
        ts1_numeric = pd.to_numeric(ts1, errors='coerce').fillna(0)
        ts2_numeric = pd.to_numeric(ts2, errors='coerce').fillna(0)
        
        # Align time series
        combined = pd.DataFrame({"ts1": ts1_numeric, "ts2": ts2_numeric}).fillna(0)
        
        # Calculate correlation at different lags
        correlations = []
        for lag in range(-max_lag, max_lag + 1):
            if lag < 0:
                ts1_lagged = combined["ts1"].iloc[:lag]
                ts2_shifted = combined["ts2"].iloc[-lag:]
            elif lag > 0:
                ts1_lagged = combined["ts1"].iloc[lag:]
                ts2_shifted = combined["ts2"].iloc[:-lag]
            else:
                ts1_lagged = combined["ts1"]
                ts2_shifted = combined["ts2"]
            
            # Ensure we have enough data points
            if len(ts1_lagged) > 1 and len(ts2_shifted) > 1:
                correlation_val = ts1_lagged.corr(ts2_shifted)
                # Handle NaN correlation
                correlation_float = self._safe_convert_to_float(correlation_val)
            else:
                correlation_float = 0.0
            
            correlations.append({"Lag": lag, "Correlation": correlation_float})
        
        return pd.DataFrame(correlations).reset_index(drop=True)
    
    def calculate_resilience_index(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate epidemic resilience index based on recovery speed and CFR.
        
        Higher index = better resilience (faster recovery, lower mortality)
        
        Args:
            data: COVID-19 DataFrame
            
        Returns:
            DataFrame with resilience scores (clean index)
        """
        self._logger.info("Calculating resilience index")
        
        # FIX: Reset index for clean DataFrame
        latest = (data.sort_values("ObservationDate")
                     .groupby("Country/Region", as_index=False)
                     .tail(1)
                     .reset_index(drop=True))
        
        # Ensure numeric columns
        for col in ["RecoveryRate", "CFR", "Confirmed"]:
            latest[col] = pd.to_numeric(latest[col], errors='coerce').fillna(0)
        
        # Components of resilience
        # Avoid division by zero
        cfr_safe = latest["CFR"].replace(0, 0.001)  # Small value to avoid division by zero
        latest["RecoverySpeed"] = latest["RecoveryRate"] / (cfr_safe + 1)
        latest["TestingCapacity"] = np.log1p(latest["Confirmed"])  # Proxy: more testing = more cases detected
        
        # Normalize components
        from sklearn.preprocessing import MinMaxScaler
        scaler = MinMaxScaler()
        
        resilience_features = latest[["RecoverySpeed", "TestingCapacity"]].fillna(0)
        
        # Ensure all values are finite
        resilience_features = resilience_features.replace([np.inf, -np.inf], 0)
        
        if len(resilience_features) > 0:
            normalized = scaler.fit_transform(resilience_features)
            
            # Calculate composite index
            latest["ResilienceIndex"] = (normalized[:, 0] * 0.7 + normalized[:, 1] * 0.3) * 100
        else:
            latest["ResilienceIndex"] = 0
        
        result = latest[["Country/Region", "Confirmed", "CFR", "RecoveryRate", "ResilienceIndex"]].copy()
        # FIX: Reset index after sorting
        result = result.sort_values("ResilienceIndex", ascending=False).reset_index(drop=True)
        
        return result

    def _safe_convert_to_float(self, value: Any) -> float:
        """
        Safely convert various types to float.
        
        Args:
            value: Input value of any type
            
        Returns:
            Float representation of the value, or 0.0 if conversion fails
            or if value is infinity
        """
        try:
            # Handle pandas NA types
            if pd.isna(value):
                return 0.0
            
            # Handle numpy types
            if hasattr(value, 'item'):
                converted = float(value.item())
            else:
                # Handle basic types
                converted = float(value)
            
            # Check for infinity (both positive and negative)
            if np.isinf(converted):
                return 0.0
            
            return converted
        except (TypeError, ValueError, OverflowError):
            return 0.0

    def _safe_abs(self, x: Any) -> float:
        """
        Safely compute absolute value for various types.
        
        Args:
            x: Input value
            
        Returns:
            Absolute value as float
        """
        try:
            float_value = self._safe_convert_to_float(x)
            return abs(float_value)
        except (TypeError, ValueError):
            return 0.0

    def _safe_reshape(self, array: np.ndarray, shape: Tuple[int, ...]) -> np.ndarray:
        """
        Safely reshape numpy array with proper type handling.
        
        Args:
            array: Input numpy array
            shape: Desired shape
            
        Returns:
            Reshaped array
        """
        try:
            # Ensure the array is the right type
            array_float = array.astype(float)
            return array_float.reshape(shape)
        except (ValueError, AttributeError) as e:
            self._logger.warning(f"Error reshaping array: {e}")
            # Return original array if reshaping fails
            return array_float