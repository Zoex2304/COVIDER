# File: src/infrastructure/io/image_io.py

import logging
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.figure import Figure


class PngImageWriter:
    """
    Concrete implementation of ImageWriter for PNG files.
    
    Single Responsibility: Write matplotlib Figures to PNG files.
    Properly manages matplotlib resources.
    """
    
    def __init__(self, base_path: Path, dpi: int = 150):
        self._base_path = base_path
        self._dpi = dpi
        self._logger = logging.getLogger(self.__class__.__name__)
        self._ensure_directory()
        # Use non-interactive backend
        plt.switch_backend("Agg")
    
    def _ensure_directory(self) -> None:
        """Ensure the base directory exists."""
        if not self._base_path.exists():
            self._base_path.mkdir(parents=True, exist_ok=True)
            self._logger.info(f"Created directory: {self._base_path}")
    
    def write(self, figure: Figure, destination: str) -> Path:
        """
        Write matplotlib Figure to PNG file.
        
        Args:
            figure: Matplotlib Figure object
            destination: Relative filename or path
            
        Returns:
            Path to written file
            
        Raises:
            IOError: If file cannot be written
        """
        file_path = self._base_path / destination
        self._logger.info(f"Writing PNG to {file_path}")
        
        try:
            figure.savefig(file_path, bbox_inches='tight', dpi=self._dpi)
            self._logger.info("Successfully wrote image")
            return file_path
        except Exception as e:
            self._logger.error(f"Failed to write PNG: {e}")
            raise IOError(f"Cannot write PNG file {file_path}: {e}") from e
        finally:
            # Always close figure to prevent memory leaks
            plt.close(figure)