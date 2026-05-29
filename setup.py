"""
WebForge-MCP 安装脚本
"""

from setuptools import setup, find_packages

setup(
    name="webforge-mcp",
    version="0.1.0",
    description="轻量级终端网站智能MCP Server生成引擎",
    long_description=open("README.md", "r", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="WebForge-MCP Contributors",
    license="MIT",
    python_requires=">=3.10",
    packages=find_packages(),
    package_dir={"": "."},
    install_requires=[],
    extras_require={
        "rich": ["rich>=13.0.0"],
        "requests": ["requests>=2.28.0"],
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "rich>=13.0.0",
            "requests>=2.28.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "webforge-mcp=webforge_mcp.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Topic :: Internet :: WWW/HTTP",
        "Topic :: Software Development :: Code Generators",
        "Environment :: Console",
    ],
)
