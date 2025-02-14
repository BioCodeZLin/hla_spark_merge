# HLA-spark: An accurate method for HLA SNP calling facilitates prioritization of genetic factors on occult hepatitis B virus infection at SNP-level

***

**HLA-spark** is a method for calling coding SNPs in human leukocyte antigen (HLA) genes from next-generation sequencing (NGS) data. It provides reliable genotype estimates by using the best-matching HLA allele(s) as the reference and transforming the HLA allele-based genotype file to GRCh38.p14 genomic coordinates. **HLA-spark** addresses the challenges of directly calling HLA mutations from NGS data, which can then be utilized in phenotype-association analyses.

[**hla\_spark**](https://github.com/HLA-spark/hla_spark) is a HLA SNP caller for a sample data. [**hla\_spark\_merge**](https://github.com/HLA-spark/hla_spark_merge) is used for merging and annotating SNP results of multiple samples to facilitate the further phenotype-association analysis.

## **hla\_spark\_merge** Installation

Download the package from Github:

    git clone https://github.com/HLA-spark/hla_spark_merge.git
    cd hla_spark_merge

**hla\_spark\_merge** uses snpEff and SnpSift for variant annotation. snpEff and SnpSift are developed by java.

Download and install Java first.

Install snpEff and SnpSift, and download datasets supporting for annotation on Linux

    cd ../
    wget -c http://sourceforge.net/projects/snpeff/files/snpEff_latest_core.zip
    unzip snpEff_latest_core.zip
    cd snpEff
    java -jar snpEff.jar download GRCh38.p14
    wget -c https://ftp.ncbi.nih.gov/snp/latest_release/VCF/GCF_000001405.40.gz
    wget -c https://ftp.ncbi.nih.gov/snp/latest_release/VCF/GCF_000001405.40.gz.tbi

Configure config\_hla\_spark\_merge.ini file

```
cd hla_spark_merge
vi hla_spark_merge/config_hla_spark_merge.ini

```

Change dbsnp, Java, snpEff and snpSift to the correct path. Others keep default if the conda env of **hla\_spark\_merge** is same with **hla\_spark**

    dbsnp = $PATH/GCF_000001405.40.gz
    Java = /usr/bin/java
    snpEff = $PATH/snpEff/snpEff.jar
    snpSift = $PATH/snpEff/SnpSift.jar

Use the conda environment created following [**hla\_spark**](https://github.com/HLA-spark/hla_spark) README file

Install **hla\_spark\_merge**

    conda activate hla_spark
    /root/anaconda3/envs/hla_spark/bin/pip install .

## **hla\_spark\_merge** usage

***

### Running **hla\_spark\_merge**

Check the command line options

    hla_spark_merge --help

### Arguments for **hla\_spark\_merge**

Required arguments

1.  \-v/--vcf-list-file: Samples' VCF files path list. No header is demanded, and each row represents a snp.vcf.gz path of a sample..

Optional arguments

1.  \-o/--output-dir, default="hla\_spark\_merging\_results/": Directory path for the output. It will be auto-created if unexist.
2.  \-p/--prefix-name, default="multiple\_samples": The prefix name for output files.
3.  \-l/--step-list, default="1,2,3":

    **hla\_spark\_merge** contains three modules. Analysis is permitted at selected steps considering the unexcepted interruption.

    **1 :** Samples' HLA SNP results integration

    **2 :** Genetic variants annotation

    **3 :** Reference SNP cluster ID (rsID) annotation

### Demo for **hla\_spark\_merge**

Merging and annotating SNP results of multiple samples.

    cd demo/merge
    hla_spark_merge -v vcf_list -o ../merge -p tests

### **hla\_spark\_merge** outputs

Annotated VCF files outputs in demo/merge path:

1: **tests.snps.merged.vcf** are produced by **1 :** Samples' HLA SNP results integration.

2: **tests.snps.anno.vcf** are produced by **2 :** Genetic variants annotation.

3: **tests.snps.rsID.vcf** are produced by **3 :** Reference SNP cluster ID (rsID) annotation
