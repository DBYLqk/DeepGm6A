from setuptools import setup, find_packages

setup(
    name='deepgm6a',
    version='1.0.0', 
    
    packages=find_packages(),

    install_requires=[
        'torch',
        'pandas',
        'numpy',      # 补上了这个基础库
        'scikit-learn',
        'joblib',
        'tqdm',
        'matplotlib',
        'seaborn',
    ],
    entry_points={
        'console_scripts': [
            'deepgm6a = deepgm6a.__main__:main' 
        ]
    },
    
    # =========================================================
    # 👇 以下信息【请务必修改为你自己的】，这是你发布 Github 的身份证明
    # =========================================================
    author='QianKunLiu',                  # <--- 改成你的名字 (拼音或英文)
    author_email='dabaiyanglqk@163.com', # <--- 改成你的邮箱
    description='Deep Learning model for m6A site prediction in plants', # <--- 改成了植物 m6A 预测
    license='MIT',
    url='https://github.com/YourUsername/DeepGm6A' # <--- 改成你未来的 GitHub 仓库地址
)