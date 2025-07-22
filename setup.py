"""Setup script for CWR CSV Converter package."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="cwr-csv-converter",
    version="0.1.0",
    author="CWR CSV Converter Team",
    author_email="support@cwrcsv.com",
    description="Convert Common Works Registration (CWR) files to CSV format",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/cwr_csv_converter",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Multimedia :: Sound/Audio :: Analysis",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "cwr-to-csv=cwr_csv_converter.cli:main",
            "cwr-validate=cwr_csv_converter.cli:validate",
            "cwr-info=cwr_csv_converter.cli:info",
        ],
    },
    keywords="cwr, csv, music, metadata, cisac, common works registration",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/cwr_csv_converter/issues",
        "Source": "https://github.com/yourusername/cwr_csv_converter",
    },
)