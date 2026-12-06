#!/usr/bin/env python3
"""
TG COLLECTOR - Setup script for packaging.
"""

from setuptools import setup, find_packages
from pathlib import Path

this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

requirements = (this_directory / "requirements.txt").read_text().strip().split('\n')

setup(
    name="tg-collector",
    version="1.0.0",
    author="TG COLLECTOR Team",
    author_email="",
    description="Advanced Telegram Terminal Edition - Public Group Analyzer & Export Tool",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/YOUR_USERNAME/TG-COLLECTOR",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX :: Linux",
        "Operating System :: Android",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Communications :: Chat",
        "Topic :: Terminals",
        "Topic :: Utilities",
    ],
    python_requires=">=3.11",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "tg-collector=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["assets/*", ".env.example"],
    },
)