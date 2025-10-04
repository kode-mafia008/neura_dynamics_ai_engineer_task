"""Setup configuration for AI Engineer Assignment."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ai-engineer-assignment",
    version="0.1.0",
    author="AI Engineer",
    description="Production-ready AI pipeline with agentic RAG capabilities",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ai-engineer-assignment",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.10",
    install_requires=[
        "langchain>=0.1.0",
        "langgraph>=0.0.40",
        "langsmith>=0.1.0",
        "openai>=1.12.0",
        "qdrant-client>=1.7.0",
        "streamlit>=1.30.0",
        "python-dotenv>=1.0.0",
        "pypdf2>=3.0.0",
        "requests>=2.31.0",
    ],
)
