from setuptools import setup, find_packages
def get_version():
    with open("hla_spark_merge/__init__.py", "rt", encoding="utf-8") as fh:
        for line in fh.readlines():
            if line.startswith('__version__'):
                delim='"' if '"' in line else "'"
                return line.split(delim)[1].strip()
    raise RuntimeError("Unable to find version string in hla_spark_merge/__init__.py")

setup(
    name='hla_spark_merge',
    version=get_version(),
    description='HLA_spark_merge is designed for merging and annotating HLA SNP results of multiple samples to facilitate the further phenotype-association analysis.',
    author='zhoulin',
    author_email='270194248@qq.com',
    url='https://github.com/BioCodeZLin/hla_spark_merge',
    packages=find_packages(),
    package_dir={"hla_spark_merge":"hla_spark_merge"},
    package_data={
      'hla_spark_merge': ['config_hla_spark_merge.ini'],
    },
    include_package_data=True,
    entry_points={
        'console_scripts':[
            'hla_spark_merge=hla_spark_merge.hla_spark_merge:hla_spark_merge'
        ],
    }
)