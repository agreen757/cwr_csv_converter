# CWR CSV Converter - Examples

This directory contains example files and usage demonstrations for the CWR CSV Converter.

## Files

### Sample CWR File
- `CW250015LYS_000.V22` - A real CWR file for testing and demonstration purposes

### Example Scripts
- `basic_usage.py` - Demonstrates basic usage of both the Python API and CLI

## Running the Examples

### Prerequisites

First, install the package and its dependencies:

```bash
# Install in development mode
pip install -e .

# Or install from PyPI (when published)
pip install cwr-csv-converter
```

### Python API Example

Run the basic usage example:

```bash
cd examples
python basic_usage.py
```

This will:
1. Convert the sample CWR file using the Python API
2. Demonstrate working with parsed data directly
3. Show different output formats
4. Display command-line usage examples

### Command Line Examples

Try these commands from the examples directory:

```bash
# Basic conversion (creates flat CSV in current directory)
cwr-to-csv CW250015LYS_000.V22

# Structured format with custom output directory
cwr-to-csv CW250015LYS_000.V22 --out=./output --format=structured

# Summary format without metadata
cwr-to-csv CW250015LYS_000.V22 --format=summary --no-metadata

# Validate the CWR file
cwr-to-csv validate CW250015LYS_000.V22

# Get file information
cwr-to-csv info CW250015LYS_000.V22

# Verbose output
cwr-to-csv CW250015LYS_000.V22 --format=structured --verbose
```

## Expected Output

The examples will create CSV files in various formats:

### Flat Format
- Single CSV with all work data in denormalized format
- File: `CW250015LYS_000_flat.csv`

### Structured Format
- Separate CSV files for different record types:
  - `CW250015LYS_000_works.csv` - Work information
  - `CW250015LYS_000_writers.csv` - Writer details
  - `CW250015LYS_000_publishers.csv` - Publisher information
  - `CW250015LYS_000_alternate_titles.csv` - Alternate titles

### Summary Format
- High-level summary with work counts
- File: `CW250015LYS_000_summary.csv`

## Understanding the Output

Each CSV format is designed for different use cases:

- **Flat**: Good for simple analysis and reporting tools
- **Structured**: Best for relational databases and complex analysis
- **Summary**: Perfect for quick overviews and dashboards

## Troubleshooting

If you encounter issues:

1. **Import errors**: Ensure the package is installed with `pip install -e .`
2. **CWR parsing errors**: The sample file should work, but other CWR files may have format issues
3. **Permission errors**: Make sure you have write permissions to the output directory

## Advanced Usage

For more advanced usage examples, see the main README.md file in the project root.

You can also examine the test files in the `tests/` directory for additional usage patterns.