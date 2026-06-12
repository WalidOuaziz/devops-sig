from setuptools import setup, find_packages

setup(
    name="geo-cli",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "click>=8.0",
        "geopandas>=1.0",
        "shapely>=2.0",
        "requests>=2.31",
        "rich>=13.0",
    ],
    entry_points={
        "console_scripts": [
            "geo-cli=geo_cli.cli:cli",
        ],
    },
)
