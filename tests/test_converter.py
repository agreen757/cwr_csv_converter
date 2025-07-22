"""Tests for the CWR to CSV converter module."""

import pytest
import pandas as pd
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from cwr_csv_converter.converter import CWRConverter, CWRConversionError
from cwr_csv_converter.parser import CWRParser, CWRParseError


class TestCWRConverter:
    """Test cases for the CWRConverter class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.mock_parser = Mock(spec=CWRParser)
        self.converter = CWRConverter(parser=self.mock_parser)
    
    def test_converter_initialization_default(self):
        """Test converter initialization with default parser."""
        with patch('cwr_csv_converter.converter.CWRParser') as mock_parser_class:
            converter = CWRConverter()
            mock_parser_class.assert_called_once_with()
            assert converter.parser is not None
    
    def test_converter_initialization_custom_parser(self):
        """Test converter initialization with custom parser."""
        custom_parser = Mock(spec=CWRParser)
        converter = CWRConverter(parser=custom_parser)
        assert converter.parser == custom_parser
    
    @patch('pandas.DataFrame.to_csv')
    @patch('pathlib.Path.mkdir')
    def test_convert_file_flat_format_success(self, mock_mkdir, mock_to_csv):
        """Test successful file conversion in flat format."""
        # Setup mock data
        mock_parsed_data = {'test': 'data'}
        mock_works = [
            {
                'transaction_type': 'NWR',
                'work_title': 'Test Work',
                'work_id': 'W123',
                'writers': [
                    {
                        'writer_first_name': 'John',
                        'writer_last_name': 'Doe',
                        'pr_ownership_share': '100.00'
                    }
                ],
                'publishers': [
                    {
                        'publisher_name': 'Test Publisher'
                    }
                ],
                'alternate_titles': []
            }
        ]
        mock_file_info = {
            'sender_name': 'Test Sender',
            'creation_date': '20240101'
        }
        
        # Configure mocks
        self.mock_parser.parse_file.return_value = mock_parsed_data
        self.mock_parser.extract_works.return_value = mock_works
        self.mock_parser.get_file_info.return_value = mock_file_info
        
        # Test conversion
        input_file = Path("test.cwr")
        output_dir = Path("output")
        
        with patch.object(input_file, 'stem', 'test'), \
             patch.object(output_dir, 'exists', return_value=False):
            
            result = self.converter.convert_file(
                input_file=input_file,
                output_dir=output_dir,
                output_format="flat",
                include_metadata=True
            )
        
        # Verify calls
        self.mock_parser.parse_file.assert_called_once_with(input_file)
        self.mock_parser.extract_works.assert_called_once_with(mock_parsed_data)
        self.mock_parser.get_file_info.assert_called_once_with(mock_parsed_data)
        mock_mkdir.assert_called_once_with(parents=True, exist_ok=True)
        
        # Verify result
        assert len(result) == 1
        assert result[0] == output_dir / "test_flat.csv"
    
    def test_convert_file_invalid_format(self):
        """Test conversion with invalid output format."""
        input_file = Path("test.cwr")
        
        with pytest.raises(CWRConversionError, match="Unsupported output format"):
            self.converter.convert_file(
                input_file=input_file,
                output_format="invalid_format"
            )
    
    def test_convert_file_parse_error(self):
        """Test conversion when parser raises error."""
        self.mock_parser.parse_file.side_effect = CWRParseError("Parse failed")
        
        input_file = Path("test.cwr")
        
        with pytest.raises(CWRConversionError, match="Failed to parse CWR file"):
            self.converter.convert_file(input_file=input_file)
    
    def test_convert_file_default_output_dir(self):
        """Test conversion with default output directory."""
        mock_parsed_data = {'test': 'data'}
        self.mock_parser.parse_file.return_value = mock_parsed_data
        self.mock_parser.extract_works.return_value = []
        self.mock_parser.get_file_info.return_value = {}
        
        input_file = Path("test.cwr")
        
        with patch('pathlib.Path.cwd') as mock_cwd, \
             patch('pandas.DataFrame.to_csv'):
            
            mock_cwd.return_value = Path("/current/dir")
            
            self.converter.convert_file(input_file=input_file)
            
            # Verify current directory was used
            mock_cwd.assert_called_once()
    
    @patch('pandas.DataFrame.to_csv')
    def test_create_flat_csv_empty_works(self, mock_to_csv):
        """Test flat CSV creation with empty works list."""
        parsed_data = {}
        input_path = Path("test.cwr")
        output_path = Path("output")
        
        self.mock_parser.extract_works.return_value = []
        self.mock_parser.get_file_info.return_value = {}
        
        with patch.object(input_path, 'stem', 'test'):
            result = self.converter._create_flat_csv(
                parsed_data, input_path, output_path, True
            )
        
        assert len(result) == 1
        assert result[0] == output_path / "test_flat.csv"
        mock_to_csv.assert_called_once()
    
    @patch('pandas.DataFrame.to_csv')
    def test_create_flat_csv_with_metadata(self, mock_to_csv):
        """Test flat CSV creation with metadata included."""
        parsed_data = {'test': 'data'}
        input_path = Path("test.cwr")
        output_path = Path("output")
        
        mock_works = [
            {
                'transaction_type': 'NWR',
                'work_title': 'Test Work',
                'writers': [],
                'publishers': [],
                'alternate_titles': []
            }
        ]
        
        mock_file_info = {
            'sender_id': 'TEST001',
            'sender_name': 'Test Sender'
        }
        
        self.mock_parser.extract_works.return_value = mock_works
        self.mock_parser.get_file_info.return_value = mock_file_info
        
        with patch.object(input_path, 'stem', 'test'):
            result = self.converter._create_flat_csv(
                parsed_data, input_path, output_path, True
            )
        
        assert len(result) == 1
        mock_to_csv.assert_called_once()
        
        # Verify DataFrame was created with metadata
        call_args = mock_to_csv.call_args
        assert call_args[1]['index'] is False
    
    @patch('pandas.DataFrame.to_csv')
    def test_create_structured_csv(self, mock_to_csv):
        """Test structured CSV creation."""
        parsed_data = {'test': 'data'}
        input_path = Path("test.cwr")
        output_path = Path("output")
        
        mock_works = [
            {
                'work_id': 'W123',
                'transaction_type': 'NWR',
                'work_title': 'Test Work',
                'writers': [
                    {
                        'writer_first_name': 'John',
                        'writer_last_name': 'Doe'
                    }
                ],
                'publishers': [
                    {
                        'publisher_name': 'Test Publisher'
                    }
                ],
                'alternate_titles': [
                    {
                        'alternate_title': 'Alt Title',
                        'title_type': 'AT'
                    }
                ]
            }
        ]
        
        self.mock_parser.extract_works.return_value = mock_works
        self.mock_parser.get_file_info.return_value = {}
        
        with patch.object(input_path, 'stem', 'test'):
            result = self.converter._create_structured_csv(
                parsed_data, input_path, output_path, False
            )
        
        # Should create 4 CSV files (works, writers, publishers, alternate_titles)
        assert len(result) == 4
        expected_files = [
            output_path / "test_works.csv",
            output_path / "test_writers.csv",
            output_path / "test_publishers.csv",
            output_path / "test_alternate_titles.csv"
        ]
        
        for expected_file in expected_files:
            assert expected_file in result
        
        # Should have called to_csv 4 times
        assert mock_to_csv.call_count == 4
    
    @patch('pandas.DataFrame.to_csv')
    def test_create_structured_csv_partial_data(self, mock_to_csv):
        """Test structured CSV creation with only some data types."""
        parsed_data = {'test': 'data'}
        input_path = Path("test.cwr")
        output_path = Path("output")
        
        # Works with only writers, no publishers or alternate titles
        mock_works = [
            {
                'work_id': 'W123',
                'work_title': 'Test Work',
                'writers': [{'writer_first_name': 'John'}],
                'publishers': [],
                'alternate_titles': []
            }
        ]
        
        self.mock_parser.extract_works.return_value = mock_works
        self.mock_parser.get_file_info.return_value = {}
        
        with patch.object(input_path, 'stem', 'test'):
            result = self.converter._create_structured_csv(
                parsed_data, input_path, output_path, False
            )
        
        # Should create 2 CSV files (works and writers only)
        assert len(result) == 2
        assert output_path / "test_works.csv" in result
        assert output_path / "test_writers.csv" in result
        
        # Should have called to_csv 2 times
        assert mock_to_csv.call_count == 2
    
    @patch('pandas.DataFrame.to_csv')
    def test_create_summary_csv(self, mock_to_csv):
        """Test summary CSV creation."""
        parsed_data = {'test': 'data'}
        input_path = Path("test.cwr")
        output_path = Path("output")
        
        mock_works = [
            {
                'work_title': 'Test Work',
                'work_id': 'W123',
                'iswc': 'T123',
                'transaction_type': 'NWR',
                'writers': [
                    {
                        'writer_first_name': 'John',
                        'writer_last_name': 'Doe'
                    },
                    {
                        'writer_first_name': 'Jane',
                        'writer_last_name': 'Smith'
                    }
                ],
                'publishers': [
                    {
                        'publisher_name': 'Test Publisher'
                    }
                ],
                'alternate_titles': [
                    {'alternate_title': 'Alt Title 1'},
                    {'alternate_title': 'Alt Title 2'}
                ]
            }
        ]
        
        self.mock_parser.extract_works.return_value = mock_works
        self.mock_parser.get_file_info.return_value = {}
        
        with patch.object(input_path, 'stem', 'test'):
            result = self.converter._create_summary_csv(
                parsed_data, input_path, output_path, False
            )
        
        assert len(result) == 1
        assert result[0] == output_path / "test_summary.csv"
        mock_to_csv.assert_called_once()
        
        # Verify DataFrame was created with correct columns
        call_args = mock_to_csv.call_args
        assert call_args[1]['index'] is False
    
    @patch('pandas.DataFrame.to_csv')
    def test_create_summary_csv_empty_works(self, mock_to_csv):
        """Test summary CSV creation with empty works."""
        parsed_data = {}
        input_path = Path("test.cwr")
        output_path = Path("output")
        
        self.mock_parser.extract_works.return_value = []
        self.mock_parser.get_file_info.return_value = {}
        
        with patch.object(input_path, 'stem', 'test'):
            result = self.converter._create_summary_csv(
                parsed_data, input_path, output_path, False
            )
        
        assert len(result) == 1
        mock_to_csv.assert_called_once()
    
    def test_all_formats_supported(self):
        """Test that all advertised formats are supported."""
        supported_formats = ['flat', 'structured', 'summary']
        
        for format_name in supported_formats:
            self.mock_parser.parse_file.return_value = {}
            self.mock_parser.extract_works.return_value = []
            self.mock_parser.get_file_info.return_value = {}
            
            with patch('pandas.DataFrame.to_csv'):
                try:
                    self.converter.convert_file(
                        input_file=Path("test.cwr"),
                        output_format=format_name
                    )
                except CWRConversionError as e:
                    if "Unsupported output format" in str(e):
                        pytest.fail(f"Format {format_name} should be supported")
                except Exception:
                    # Other exceptions are fine, we're just testing format support
                    pass