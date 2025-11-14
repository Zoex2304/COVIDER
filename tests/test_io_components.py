# File: tests/test_io_components.py

import pytest
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.figure import Figure
from src.infrastructure.io.csv_io import CsvDataReader, CsvDataWriter
from src.infrastructure.io.image_io import PngImageWriter


class TestCsvDataReader:
    """Test suite for CSV reader."""
    
    def test_reads_csv_successfully(self, tmp_path):
        """Test successful CSV reading."""
        # Create test CSV
        csv_path = tmp_path / "test.csv"
        test_data = pd.DataFrame({'col1': [1, 2], 'col2': ['A', 'B']})
        test_data.to_csv(csv_path, index=False)
        
        # Read using reader
        reader = CsvDataReader(base_path=tmp_path)
        result = reader.read("test.csv")
        
        # Verify
        pd.testing.assert_frame_equal(result, test_data)
    
    def test_raises_error_file_not_found(self, tmp_path):
        """Test error handling for missing file."""
        reader = CsvDataReader(base_path=tmp_path)
        
        with pytest.raises(FileNotFoundError):
            reader.read("nonexistent.csv")
    
    def test_handles_problematic_dtypes(self, tmp_path):
        """Test handling of mixed-type columns."""
        csv_path = tmp_path / "test.csv"
        # Create CSV with mixed types
        with open(csv_path, 'w') as f:
            f.write("Province/State,Value\n")
            f.write("Text,100\n")
            f.write(",200\n")
        
        reader = CsvDataReader(base_path=tmp_path)
        result = reader.read("test.csv")
        
        # Should not raise warning
        assert len(result) == 2


class TestCsvDataWriter:
    """Test suite for CSV writer."""
    
    def test_writes_csv_successfully(self, tmp_path):
        """Test successful CSV writing."""
        test_data = pd.DataFrame({'col1': [1, 2], 'col2': ['A', 'B']})
        
        writer = CsvDataWriter(base_path=tmp_path)
        result_path = writer.write(test_data, "output.csv")
        
        # Verify file exists
        assert result_path.exists()
        assert result_path.name == "output.csv"
        
        # Verify content
        loaded = pd.read_csv(result_path)
        pd.testing.assert_frame_equal(loaded, test_data)
    
    def test_creates_directory_if_missing(self, tmp_path):
        """Test that writer creates directory if it doesn't exist."""
        nested_path = tmp_path / "nested" / "path"
        writer = CsvDataWriter(base_path=nested_path)
        
        # Directory should be created
        assert nested_path.exists()
    
    def test_returns_correct_path(self, tmp_path):
        """Test that writer returns correct output path."""
        test_data = pd.DataFrame({'col1': [1]})
        writer = CsvDataWriter(base_path=tmp_path)
        
        result_path = writer.write(test_data, "test.csv")
        assert result_path == tmp_path / "test.csv"


class TestPngImageWriter:
    """Test suite for PNG image writer."""
    
    def test_writes_image_successfully(self, tmp_path):
        """Test successful image writing."""
        # Create test figure
        fig, ax = plt.subplots()
        ax.plot([1, 2, 3])
        
        writer = PngImageWriter(base_path=tmp_path)
        result_path = writer.write(fig, "test.png")
        
        # Verify file exists
        assert result_path.exists()
        assert result_path.name == "test.png"
        assert result_path.stat().st_size > 0
    
    def test_closes_figure_after_writing(self, tmp_path):
        """Test that figure is properly closed."""
        fig, ax = plt.subplots()
        ax.plot([1, 2, 3])
        
        # Track figure number
        fig_num = fig.number
        
        writer = PngImageWriter(base_path=tmp_path)
        writer.write(fig, "test.png")
        
        # Figure should be closed
        assert fig_num not in plt.get_fignums()
    
    def test_closes_figure_on_error(self, tmp_path):
        """Test that figure is closed even if writing fails."""
        fig, ax = plt.subplots()
        fig_num = fig.number
        
        # Use invalid path to trigger error
        writer = PngImageWriter(base_path=tmp_path)
        
        try:
            # Try to write to invalid location
            writer.write(fig, "/invalid/path/test.png")
        except IOError:
            pass
        
        # Figure should still be closed
        assert fig_num not in plt.get_fignums()
    
    def test_creates_directory_if_missing(self, tmp_path):
        """Test that writer creates directory if it doesn't exist."""
        nested_path = tmp_path / "nested" / "reports"
        writer = PngImageWriter(base_path=nested_path)
        
        # Directory should be created
        assert nested_path.exists()