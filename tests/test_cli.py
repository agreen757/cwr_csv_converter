"""Tests for the CLI module."""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch
from click.testing import CliRunner

from cwr_csv_converter.cli import main, validate, info
from cwr_csv_converter.converter import CWRConversionError
from cwr_csv_converter.parser import CWRParseError


class TestCLI:
    """Test cases for the CLI module."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.runner = CliRunner()
    
    def test_main_help(self):
        """Test main command help."""
        result = self.runner.invoke(main, ['--help'])
        assert result.exit_code == 0
        assert 'Convert Common Works Registration' in result.output
        assert 'INPUT_FILE' in result.output
        assert '--out' in result.output
        assert '--format' in result.output
    
    @patch('cwr_csv_converter.cli.CWRConverter')
    def test_main_basic_conversion(self, mock_converter_class):
        """Test basic file conversion."""
        # Setup mock
        mock_converter = Mock()
        mock_converter.convert_file.return_value = [Path('output.csv')]
        mock_converter_class.return_value = mock_converter
        
        with self.runner.isolated_filesystem():
            # Create a test input file
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(main, ['test.cwr'])
            
            assert result.exit_code == 0
            assert 'Conversion completed successfully' in result.output
            
            # Verify converter was called correctly
            mock_converter.convert_file.assert_called_once_with(
                input_file=test_file,
                output_dir=Path.cwd(),
                output_format='flat',
                include_metadata=True
            )
    
    @patch('cwr_csv_converter.cli.CWRConverter')
    def test_main_with_output_dir(self, mock_converter_class):
        """Test conversion with custom output directory."""
        mock_converter = Mock()
        mock_converter.convert_file.return_value = [Path('output/test.csv')]
        mock_converter_class.return_value = mock_converter
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(main, ['test.cwr', '--out', 'custom_output'])
            
            assert result.exit_code == 0
            mock_converter.convert_file.assert_called_once_with(
                input_file=test_file,
                output_dir=Path('custom_output'),
                output_format='flat',
                include_metadata=True
            )
    
    @patch('cwr_csv_converter.cli.CWRConverter')
    def test_main_with_format_option(self, mock_converter_class):
        """Test conversion with different format."""
        mock_converter = Mock()
        mock_converter.convert_file.return_value = [Path('output.csv')]
        mock_converter_class.return_value = mock_converter
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(main, ['test.cwr', '--format', 'structured'])
            
            assert result.exit_code == 0
            mock_converter.convert_file.assert_called_once_with(
                input_file=test_file,
                output_dir=Path.cwd(),
                output_format='structured',
                include_metadata=True
            )
    
    @patch('cwr_csv_converter.cli.CWRConverter')
    def test_main_no_metadata(self, mock_converter_class):
        """Test conversion with metadata disabled."""
        mock_converter = Mock()
        mock_converter.convert_file.return_value = [Path('output.csv')]
        mock_converter_class.return_value = mock_converter
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(main, ['test.cwr', '--no-metadata'])
            
            assert result.exit_code == 0
            mock_converter.convert_file.assert_called_once_with(
                input_file=test_file,
                output_dir=Path.cwd(),
                output_format='flat',
                include_metadata=False
            )
    
    @patch('cwr_csv_converter.cli.CWRConverter')
    def test_main_verbose_mode(self, mock_converter_class):
        """Test conversion with verbose logging."""
        mock_converter = Mock()
        mock_converter.convert_file.return_value = [Path('output.csv')]
        mock_converter_class.return_value = mock_converter
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            with patch('logging.getLogger') as mock_get_logger:
                mock_logger = Mock()
                mock_get_logger.return_value = mock_logger
                
                result = self.runner.invoke(main, ['test.cwr', '--verbose'])
                
                assert result.exit_code == 0
                # Verify logging level was set to DEBUG
                mock_logger.setLevel.assert_called()
    
    @patch('cwr_csv_converter.cli.CWRConverter')
    def test_main_quiet_mode(self, mock_converter_class):
        """Test conversion with quiet logging."""
        mock_converter = Mock()
        mock_converter.convert_file.return_value = [Path('output.csv')]
        mock_converter_class.return_value = mock_converter
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(main, ['test.cwr', '--quiet'])
            
            assert result.exit_code == 0
            # In quiet mode, normal success messages should be suppressed
            assert 'Conversion completed successfully' not in result.output
    
    def test_main_nonexistent_file(self):
        """Test conversion with non-existent input file."""
        result = self.runner.invoke(main, ['nonexistent.cwr'])
        assert result.exit_code == 2  # Click's error code for bad parameter
        assert 'does not exist' in result.output
    
    def test_main_directory_as_input(self):
        """Test conversion with directory instead of file."""
        with self.runner.isolated_filesystem():
            # Create a directory instead of a file
            test_dir = Path('test_dir')
            test_dir.mkdir()
            
            result = self.runner.invoke(main, ['test_dir'])
            assert result.exit_code == 1
            assert 'is not a valid file' in result.output
    
    @patch('cwr_csv_converter.cli.CWRConverter')
    def test_main_conversion_error(self, mock_converter_class):
        """Test handling of conversion errors."""
        mock_converter = Mock()
        mock_converter.convert_file.side_effect = CWRConversionError("Conversion failed")
        mock_converter_class.return_value = mock_converter
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(main, ['test.cwr'])
            
            assert result.exit_code == 1
            assert 'Error: Conversion failed' in result.output
    
    @patch('cwr_csv_converter.cli.CWRConverter')
    def test_main_parse_error(self, mock_converter_class):
        """Test handling of parse errors."""
        mock_converter = Mock()
        mock_converter.convert_file.side_effect = CWRParseError("Parse failed")
        mock_converter_class.return_value = mock_converter
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(main, ['test.cwr'])
            
            assert result.exit_code == 1
            assert 'Error: Parse failed' in result.output
    
    @patch('cwr_csv_converter.cli.CWRConverter')
    def test_main_keyboard_interrupt(self, mock_converter_class):
        """Test handling of keyboard interrupt."""
        mock_converter = Mock()
        mock_converter.convert_file.side_effect = KeyboardInterrupt()
        mock_converter_class.return_value = mock_converter
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(main, ['test.cwr'])
            
            assert result.exit_code == 1
            assert 'Operation cancelled by user' in result.output
    
    def test_main_version(self):
        """Test version option."""
        result = self.runner.invoke(main, ['--version'])
        assert result.exit_code == 0
        assert '0.1.0' in result.output
    
    def test_invalid_format_option(self):
        """Test invalid format option."""
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(main, ['test.cwr', '--format', 'invalid'])
            
            # Click should reject invalid choice before our code runs
            assert result.exit_code == 2
            assert 'Invalid value' in result.output


class TestValidateCommand:
    """Test cases for the validate command."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.runner = CliRunner()
    
    @patch('cwr_csv_converter.cli.CWRParser')
    def test_validate_success(self, mock_parser_class):
        """Test successful file validation."""
        mock_parser = Mock()
        mock_parser.parse_file.return_value = {'test': 'data'}
        mock_parser.extract_works.return_value = [{'work': 'test'}]
        mock_parser.get_file_info.return_value = {
            'sender_name': 'Test Sender',
            'creation_date': '20240101'
        }
        mock_parser_class.return_value = mock_parser
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(validate, ['test.cwr'])
            
            assert result.exit_code == 0
            assert '✓ CWR file is valid' in result.output
            assert 'Test Sender' in result.output
            assert 'Works found: 1' in result.output
    
    @patch('cwr_csv_converter.cli.CWRParser')
    def test_validate_parse_error(self, mock_parser_class):
        """Test validation with parse error."""
        mock_parser = Mock()
        mock_parser.parse_file.side_effect = CWRParseError("Invalid CWR")
        mock_parser_class.return_value = mock_parser
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(validate, ['test.cwr'])
            
            assert result.exit_code == 1
            assert '✗ CWR file validation failed' in result.output


class TestInfoCommand:
    """Test cases for the info command."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.runner = CliRunner()
    
    @patch('cwr_csv_converter.cli.CWRParser')
    def test_info_success(self, mock_parser_class):
        """Test successful file info display."""
        mock_parser = Mock()
        mock_parser.parse_file.return_value = {'test': 'data'}
        mock_parser.extract_works.return_value = [
            {
                'transaction_type': 'NWR',
                'writers': [{'name': 'writer1'}, {'name': 'writer2'}],
                'publishers': [{'name': 'pub1'}]
            },
            {
                'transaction_type': 'REV',
                'writers': [{'name': 'writer3'}],
                'publishers': []
            }
        ]
        mock_parser.get_file_info.return_value = {
            'sender_id': 'TEST001',
            'sender_name': 'Test Sender',
            'creation_date': '20240101',
            'creation_time': '1200',
            'character_set': 'ASCII'
        }
        mock_parser_class.return_value = mock_parser
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(info, ['test.cwr'])
            
            assert result.exit_code == 0
            assert 'CWR File Information' in result.output
            assert 'TEST001' in result.output
            assert 'Test Sender' in result.output
            assert 'Total Works: 2' in result.output
            assert 'Total Writers: 3' in result.output
            assert 'Total Publishers: 1' in result.output
            assert 'NWR: 1' in result.output
            assert 'REV: 1' in result.output
    
    @patch('cwr_csv_converter.cli.CWRParser')
    def test_info_empty_works(self, mock_parser_class):
        """Test info command with no works."""
        mock_parser = Mock()
        mock_parser.parse_file.return_value = {'test': 'data'}
        mock_parser.extract_works.return_value = []
        mock_parser.get_file_info.return_value = {
            'sender_name': 'Test Sender'
        }
        mock_parser_class.return_value = mock_parser
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(info, ['test.cwr'])
            
            assert result.exit_code == 0
            assert 'Total Works: 0' in result.output
    
    @patch('cwr_csv_converter.cli.CWRParser')
    def test_info_parse_error(self, mock_parser_class):
        """Test info command with parse error."""
        mock_parser = Mock()
        mock_parser.parse_file.side_effect = CWRParseError("Parse failed")
        mock_parser_class.return_value = mock_parser
        
        with self.runner.isolated_filesystem():
            test_file = Path('test.cwr')
            test_file.write_text('test content')
            
            result = self.runner.invoke(info, ['test.cwr'])
            
            assert result.exit_code == 1
            assert 'Error: Parse failed' in result.output