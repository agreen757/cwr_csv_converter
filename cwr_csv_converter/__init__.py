"""
CWR CSV Converter - Convert Common Works Registration files to CSV format.

This package provides tools to parse CWR (Common Works Registration) files
and convert them to CSV format for easier data analysis and manipulation.
"""

__version__ = "0.1.0"
__author__ = "CWR CSV Converter Team"
__email__ = "support@cwrcsv.com"

from .converter import CWRConverter
from .new_parser import NewCWRParser

__all__ = ["CWRConverter", "NewCWRParser"]
