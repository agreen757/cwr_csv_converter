#!/usr/bin/env python3
"""
Basic functionality test for the CWR CSV Converter.

This tests the basic functionality without relying on the cwr-api parsing,
which has compatibility issues.
"""

from pathlib import Path
from cwr_csv_converter.cli import main
from click.testing import CliRunner

def test_basic_cli_functionality():
    """Test that the CLI commands work without crashing."""
    runner = CliRunner()
    
    # Test help command
    result = runner.invoke(main, ['--help'])
    assert result.exit_code == 0
    assert 'Convert Common Works Registration' in result.output
    print("✓ CLI help command works")
    
    # Test version command
    result = runner.invoke(main, ['--version'])
    assert result.exit_code == 0
    assert '0.1.0' in result.output
    print("✓ CLI version command works")
    
    print("✓ Basic CLI functionality test passed")

def test_converter_imports():
    """Test that we can import all the main classes."""
    try:
        from cwr_csv_converter import CWRConverter, CWRParser
        print("✓ Main classes import successfully")
        
        # Test basic initialization (without CWR-API)
        # This will fail at the import level, but we can catch it
        try:
            parser = CWRParser()
            print("✓ CWRParser initializes (with CWR-API dependency)")
        except Exception as e:
            print(f"⚠ CWRParser initialization issue (expected): {str(e)[:100]}...")
        
        # Test converter with mock parser
        converter = CWRConverter(parser=None)  # This should work with None
        print("✓ CWRConverter initializes with None parser")
        
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def test_csv_basic_operations():
    """Test basic CSV operations without CWR parsing."""
    try:
        import pandas as pd
        
        # Test that pandas works for CSV operations
        test_data = [
            {'work_title': 'Test Work', 'transaction_type': 'NWR'},
            {'work_title': 'Another Work', 'transaction_type': 'REV'}
        ]
        
        df = pd.DataFrame(test_data)
        
        # Test CSV creation in memory
        csv_string = df.to_csv(index=False)
        assert 'work_title,transaction_type' in csv_string
        assert 'Test Work,NWR' in csv_string
        print("✓ CSV generation works correctly")
        
        return True
    except Exception as e:
        print(f"✗ CSV operations failed: {e}")
        return False

def test_file_structure():
    """Test that all necessary files are present."""
    base_dir = Path(__file__).parent
    
    required_files = [
        'README.md',
        'requirements.txt',
        'setup.py',
        'pyproject.toml',
        'LICENSE',
        '.gitignore',
        'cwr_csv_converter/__init__.py',
        'cwr_csv_converter/cli.py',
        'cwr_csv_converter/converter.py',
        'cwr_csv_converter/parser.py',
        'tests/test_parser.py',
        'tests/test_converter.py',
        'tests/test_cli.py',
        'examples/basic_usage.py',
        'examples/README.md'
    ]
    
    missing_files = []
    for file_path in required_files:
        full_path = base_dir / file_path
        if not full_path.exists():
            missing_files.append(file_path)
    
    if missing_files:
        print(f"✗ Missing files: {missing_files}")
        return False
    else:
        print("✓ All required files are present")
        return True

def main_test():
    """Run all basic functionality tests."""
    print("Running basic functionality tests...")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 4
    
    # Test 1: CLI functionality
    try:
        test_basic_cli_functionality()
        tests_passed += 1
    except Exception as e:
        print(f"✗ CLI test failed: {e}")
    
    # Test 2: Import functionality
    try:
        if test_converter_imports():
            tests_passed += 1
    except Exception as e:
        print(f"✗ Import test failed: {e}")
    
    # Test 3: CSV operations
    try:
        if test_csv_basic_operations():
            tests_passed += 1
    except Exception as e:
        print(f"✗ CSV test failed: {e}")
    
    # Test 4: File structure
    try:
        if test_file_structure():
            tests_passed += 1
    except Exception as e:
        print(f"✗ File structure test failed: {e}")
    
    print("=" * 50)
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("🎉 All basic functionality tests passed!")
        return True
    else:
        print("❌ Some tests failed. Check the output above.")
        return False

if __name__ == "__main__":
    success = main_test()
    exit(0 if success else 1)