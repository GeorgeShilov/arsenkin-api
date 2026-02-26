#!/usr/bin/env python3
"""
Setup script for arsenkin-api package.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_path = Path(__file__).parent / "README.md"
long_description = ""
if readme_path.exists():
    long_description = readme_path.read_text(encoding="utf-8")

# Read version from package
version = "0.1.0"
init_path = Path(__file__).parent / "arsenkin_api" / "__init__.py"
if init_path.exists():
    for line in init_path.read_text().split("\n"):
        if line.startswith("__version__"):
            version = line.split("=")[1].strip().strip('"\'')
            break

setup(
    name="arsenkin-api",
    version=version,
    author="SEO Claw",
    author_email="seo@arsenkin.ru",
    description="Python client for Arsenkin.ru SERP analysis API",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/seoclaw/arsenkin-api",
    project_urls={
        "Bug Tracker": "https://github.com/seoclaw/arsenkin-api/issues",
        "Documentation": "https://github.com/seoclaw/arsenkin-api#readme",
    },
    packages=find_packages(exclude=["tests", "tests.*"]),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Information Technology",
        "Topic :: Internet :: WWW/HTTP :: Indexing/Search",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=[
        "httpx>=0.25.0",
    ],
    extras_require={
        "pandas": ["pandas>=1.5.0"],
        "excel": ["pandas>=1.5.0", "openpyxl>=3.0.0"],
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "ruff>=0.1.0",
            "mypy>=1.0.0",
        ],
        "all": [
            "pandas>=1.5.0",
            "openpyxl>=3.0.0",
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "ruff>=0.1.0",
            "mypy>=1.0.0",
        ],
    },
    keywords="seo serp api yandex google search rankings arsenkin",
    license="MIT",
    include_package_data=True,
    zip_safe=False,
)
