from setuptools import setup, find_packages

setup(
    name="moa-agentic",
    version="0.1.0",
    description="Generic Mixture of Agents orchestrator — bring your own agents, dispatch, synthesize, decide",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="Massimo Londi",
    author_email="trendifai@gmail.com",
    url="https://github.com/Trendifai/moa-agentic",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "agentstate",
    ],
    extras_require={
        "llm": ["httpx>=0.27"],
        "dev": ["pytest>=7", "pytest-asyncio>=0.21"],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
