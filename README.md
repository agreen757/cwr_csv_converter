# CWR CSV Converter

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PyPI version](https://badge.fury.io/py/cwr-csv-converter.svg)](https://badge.fury.io/py/cwr-csv-converter)

Convert Common Works Registration (CWR) files to CSV format for easier data analysis and manipulation.

## Overview

The CWR CSV Converter is a Python package that parses Common Works Registration (CWR) files and converts them to various CSV formats. CWR is the globally recognized standard for the registration and revision of musical works, overseen by CISAC (International Confederation of Societies of Authors and Composers).

This tool is designed for music industry professionals, data analysts, and developers who need to work with CWR data in a more accessible format.

## Features

- **Multiple Output Formats**: Generate flat, structured, or summary CSV files
- **Comprehensive Data Extraction**: Extracts works, writers, publishers, and alternate titles
- **Command-Line Interface**: Easy-to-use CLI with flexible options
- **File Validation**: Validate CWR files before conversion
- **Metadata Support**: Include or exclude file metadata in output
- **Robust Error Handling**: Clear error messages and logging
- **Type Hints**: Full type hint support for better IDE integration

## Installation

### From PyPI (Recommended)

```bash
pip install cwr-csv-converter
```

### From Source

```bash
git clone https://github.com/yourusername/cwr_csv_converter.git
cd cwr_csv_converter
pip install -e .
```

### Development Installation

```bash
git clone https://github.com/yourusername/cwr_csv_converter.git
cd cwr_csv_converter
pip install -e ".[dev]"
```

## Quick Start

### Command Line Usage

Convert a CWR file to CSV:

```bash
cwr-to-csv my_works.cwr
```

Specify output directory and format:

```bash
cwr-to-csv my_works.cwr --out=/path/to/output --format=structured
```

Get help:

```bash
cwr-to-csv --help
```

### Python API Usage

```python
from cwr_csv_converter import CWRConverter

# Initialize converter
converter = CWRConverter()

# Convert CWR file to CSV
output_files = converter.convert_file(
    input_file="my_works.cwr",
    output_dir="./output",
    output_format="flat",
    include_metadata=True
)

print(f"Generated files: {output_files}")
```

## Output Formats

### Flat Format (Default)

Creates a single CSV file with all work data in a denormalized format. Each row represents a work with associated writer and publisher information.

**Example output**: `my_works_flat.csv`

### Structured Format

Creates separate CSV files for different record types:
- `my_works_works.csv` - Work information
- `my_works_writers.csv` - Writer details
- `my_works_publishers.csv` - Publisher information  
- `my_works_alternate_titles.csv` - Alternate titles

### Summary Format

Creates a high-level summary CSV with basic work information and counts of associated records.

**Example output**: `my_works_summary.csv`

## Command Line Interface

### Main Command

```bash
cwr-to-csv [OPTIONS] INPUT_FILE
```

**Arguments:**
- `INPUT_FILE`: Path to the CWR file to convert

**Options:**
- `--out PATH`: Output directory for CSV files (default: current directory)
- `--format [flat|structured|summary]`: Output CSV format (default: flat)
- `--no-metadata`: Exclude file metadata from output
- `--verbose, -v`: Enable verbose logging
- `--quiet, -q`: Suppress output except errors
- `--version`: Show version information
- `--help`: Show help message

### Additional Commands

**Validate a CWR file:**
```bash
cwr-to-csv validate my_works.cwr
```

**Get file information:**
```bash
cwr-to-csv info my_works.cwr
```

## Examples

### Basic Conversion

```bash
# Convert to flat CSV in current directory
cwr-to-csv works.cwr

# Convert to structured format
cwr-to-csv works.cwr --format=structured

# Convert with custom output directory
cwr-to-csv works.cwr --out=/home/user/csv_files
```

### Advanced Usage

```bash
# Verbose conversion without metadata
cwr-to-csv works.cwr --format=summary --no-metadata --verbose

# Quiet conversion (only show errors)
cwr-to-csv works.cwr --quiet

# Validate file before conversion
cwr-to-csv validate works.cwr
cwr-to-csv works.cwr  # Only convert if validation passes
```

### Python API Examples

```python
from pathlib import Path
from cwr_csv_converter import CWRConverter, CWRParser

# Basic conversion
converter = CWRConverter()
files = converter.convert_file("works.cwr", output_format="structured")

# Custom parser configuration
parser = CWRParser(validate=False)  # Skip validation for faster parsing
converter = CWRConverter(parser=parser)
files = converter.convert_file("works.cwr")

# Working with parsed data directly
parser = CWRParser()
parsed_data = parser.parse_file("works.cwr")
works = parser.extract_works(parsed_data)
file_info = parser.get_file_info(parsed_data)

print(f"Found {len(works)} works")
print(f"File sender: {file_info.get('sender_name')}")
```

## CWR Format Support

This converter supports CWR versions 2.1 and 2.2, which are the most commonly used versions in the industry. The parser can handle:

- **File-level records**: HDR (Header), TRL (Trailer)
- **Group-level records**: GRH (Group Header), GRT (Group Trailer)  
- **Transaction records**: NWR (New Work Registration), REV (Revision)
- **Detail records**: 
  - SWR (Writer)
  - SPU (Publisher) 
  - SPT (Publisher Territory)
  - SWT (Writer Territory)
  - PWR (Performing Artist)
  - ALT (Alternate Title)
  - PER (Performance Data)
  - REC (Recording Data)
  - ORN (Work Origin)

## CSV Output Schema

### Flat Format Columns

The flat format includes columns for:

**Work Information:**
- `transaction_type`, `transaction_sequence`
- `work_title`, `work_id`, `submitter_work_n`, `iswc`
- `copyright_date`, `copyright_number`
- `duration`, `language_code`, `work_type`
- `recorded_indicator`, `text_music_relationship`
- `musical_work_distribution_category`

**Writer Information:**
- `writer_first_name`, `writer_last_name`
- `writer_ipi_name_n`, `writer_ipi_base_n`
- `writer_designation_code`, `work_for_hire`
- `writer_pr_society`, `writer_pr_ownership_share`
- `writer_mr_society`, `writer_mr_ownership_share` 
- `writer_sr_society`, `writer_sr_ownership_share`

**Publisher Information:**
- `publisher_name`, `publisher_ipi_name_n`, `publisher_ipi_base_n`
- `submitter_agreement_n`

**File Metadata (if enabled):**
- `file_sender_id`, `file_sender_name`
- `file_creation_date`, `file_transmission_date`

### Structured Format Schemas

**Works CSV:**
- All work-level fields plus metadata
- `work_id` as primary identifier

**Writers CSV:**
- `work_id` (foreign key)
- `writer_sequence` 
- All writer-specific fields

**Publishers CSV:**
- `work_id` (foreign key)
- `publisher_sequence`
- All publisher-specific fields

**Alternate Titles CSV:**
- `work_id` (foreign key)
- `alternate_title_sequence`
- `alternate_title`, `title_type`, `language_code`

## Error Handling

The converter provides comprehensive error handling:

**Common Errors:**
- `CWRParseError`: Raised when CWR file parsing fails
- `CWRConversionError`: Raised when CSV conversion fails
- `FileNotFoundError`: Input file doesn't exist
- `PermissionError`: Insufficient permissions for file operations

**Error Information:**
All errors include descriptive messages to help diagnose issues. Use `--verbose` flag for detailed error information and stack traces.

## Logging

The package uses Python's standard logging module:

- **INFO**: General operation information
- **WARNING**: Non-fatal issues that don't prevent conversion
- **ERROR**: Fatal errors that stop conversion
- **DEBUG**: Detailed debugging information (use `--verbose`)

Configure logging in your Python code:

```python
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

# Or configure specific logger
logger = logging.getLogger('cwr_csv_converter')
logger.setLevel(logging.DEBUG)
```

## Dependencies

- **cwr-api**: Core CWR parsing functionality
- **click**: Command-line interface framework
- **pandas**: CSV handling and data manipulation
- **pathlib2**: Enhanced path handling
- **typing-extensions**: Type hint support

## Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup

```bash
git clone https://github.com/yourusername/cwr_csv_converter.git
cd cwr_csv_converter

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -e ".[dev]"

# Run tests
python -m pytest

# Format code
black .
```

### Running Tests

```bash
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=cwr_csv_converter

# Run specific test file
python -m pytest tests/test_converter.py
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/cwr_csv_converter/issues)
- **Documentation**: This README and inline code documentation
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/cwr_csv_converter/discussions)

## Acknowledgments

- **CISAC** for defining the CWR standard
- **WESO** for the cwr-api library that powers the parsing functionality
- The music industry professionals who provided feedback and testing

## Changelog

### Version 0.1.0
- Initial release
- Support for CWR 2.1 and 2.2 formats
- Three output formats: flat, structured, summary
- Command-line interface with validation and info commands
- Comprehensive error handling and logging
- Full type hint support

---

**Note**: This converter is designed for CWR files that comply with CISAC standards. Results may vary with files that have non-standard extensions or validation issues. Always validate your CWR files before conversion for best results.