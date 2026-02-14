from setuptools import setup, find_packages

setup(
    name='DeepGm6A',
    version='0.1.0',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'torch>=2.0',
        'pandas',
        'numpy',
        'scikit-learn',
        'tqdm',
        'joblib',
        'matplotlib',
        'seaborn',
        'biopython'
    ],
    entry_points={
        'console_scripts': [
            'deepgm6a=deepgm6a.__main__:main',
        ],
    },
    author='DBYLqk',
    author_email='dabaiyanglqk@163.com',
    description='Deep Learning model for m6A site prediction in plants',
    url='https://github.com/DBYLqk/DeepGm6A',
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
