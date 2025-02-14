import argparse
import configparser
import time
import subprocess

import warnings
warnings.filterwarnings('ignore')

import os
current_dir=os.path.dirname(os.path.abspath(__file__))
configfile=os.path.join(current_dir,'config_hla_spark_merge.ini')

def startTime():
    start_time = time.time()
    print(time.strftime('HLA_spark_merge starts at %Y/%m/%d %H:%M:%S', time.localtime(start_time)))
    return start_time


def spendTime(start_time):
    end_time = time.time()
    print(time.strftime('HLA_spark_merge ends at %Y/%m/%d %H:%M:%S', time.localtime(end_time)))
    spend = end_time - start_time
    print(f"Real time: {spend:.4f}")
    h = int(spend / 3600)
    remain = spend % 3600
    m = int(remain / 60)
    remain = remain % 60
    s = int(remain)
    return f"{h}h{m}m{s}s"

def mkdir(path):
    if not os.path.exists(path):
        os.makedirs(path)
    return os.path.abspath(path)
def rmfile(file):
    if os.path.exists(file):
        os.remove(file)

def vcf_merge_module(vcf_list,merge_file,config):
    print('Merging samples\' HLA SNP results ...')
    # bcftools
    elems = [config.get('soft', 'Bcftools'), 'merge']
    elems.extend(vcf_list)
    elems.append('> ' + merge_file)
    command=' '.join(elems)
    print(command)
    subprocess.call(command,shell=True)
    gz_vcf = merge_file + '.gz'
    command = config.get('soft', 'Bgzip') + ' -c -f ' + merge_file + ' > ' + gz_vcf
    subprocess.call(command, shell=True)
    command = '{bcftools} index {gz_vcf}'.format(bcftools=config.get('soft', 'Bcftools'), gz_vcf=gz_vcf)
    subprocess.call(command, shell=True)

def snpEff_anno_module(merge_file,anno_file,config):
    print('Annotating genetic variants ...')
    # annotation:snp_eff
    command="{java} -jar {snpEff} {version} {mut}>{mut_snpEff}".format(java=config.get('soft', 'Java'), snpEff=config.get('soft', 'snpEff'),
                       version=config.get('paras', 'homo_sapiens'), mut=merge_file, mut_snpEff=anno_file)
    subprocess.call(command, shell=True)
    gz_vcf = anno_file + '.gz'
    command = config.get('soft', 'Bgzip') + ' -c -f ' + anno_file + ' > ' + gz_vcf
    subprocess.call(command, shell=True)
    command = '{bcftools} index {gz_vcf}'.format(bcftools=config.get('soft', 'Bcftools'), gz_vcf=gz_vcf)
    subprocess.call(command, shell=True)

def rsID_anno_module(outdir,anno_file,rsID_annofile,config):
    print('Annotating rsID ...')
    tmp_file = outdir + '/snp.tmp.vcf'
    # annotation:rs_id
    command="sed 's/HSCHR6_MHC_QBL_CTG1/NT_167248.2/g;s/HSCHR6_MHC_SSTO_CTG1/NT_167249.2/g;s/chr6/NC_000006.12/g' {anno_file}>{tmp_file}".format(anno_file=anno_file,tmp_file=tmp_file)
    subprocess.call(command, shell=True)
    command="{java} -jar {snpSift} annotate {dbsnp_file} {snpeff_file} > {dbsnp_vcf}".format(java=config.get('soft', 'Java'), snpSift=config.get('soft', 'snpSift'),
                       dbsnp_file=config.get('paths', 'dbsnp'), snpeff_file=tmp_file, dbsnp_vcf=rsID_annofile)
    subprocess.call(command,shell=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    command="sed -i 's/NT_167248.2/HSCHR6_MHC_QBL_CTG1/g;s/NT_167249.2/HSCHR6_MHC_SSTO_CTG1/g;s/NC_000006.12/chr6/g' {dbsnp_vcf}".format(dbsnp_vcf=rsID_annofile)
    subprocess.call(command, shell=True)
    rmfile(tmp_file)
    gz_vcf = rsID_annofile + '.gz'
    command = config.get('soft', 'Bgzip') + ' -c -f ' + rsID_annofile + ' > ' + gz_vcf
    subprocess.call(command, shell=True)
    command = '{bcftools} index {gz_vcf}'.format(bcftools=config.get('soft', 'Bcftools'), gz_vcf=gz_vcf)
    subprocess.call(command, shell=True)

def run_hla_spark_merge(vcf_list_file,output_dir='hla_spark_merging_results',prefix_name='multiple_samples',step_list='1,2,3'):
    start_time = startTime()
    with open(vcf_list_file,'r') as file:
        vcf_list=[]
        for line in file.readlines():
            vcf_list.append(line.strip())
    print(vcf_list)

    mkdir(output_dir)
    steps_list = step_list.split(",")

    merge_file=output_dir+'/'+prefix_name+'.snps.merged.vcf'
    anno_file=output_dir+'/'+prefix_name+'.snps.anno.vcf'
    rsID_annofile=output_dir+'/'+prefix_name+'.snps.rsID.vcf'
    config = configparser.ConfigParser()
    config.read(configfile)
    if "1" in steps_list:
        vcf_merge_module(vcf_list,merge_file,config)
    if "2" in steps_list:
        snpEff_anno_module(merge_file,anno_file,config)
    if "3" in steps_list:
        rsID_anno_module(output_dir,anno_file,rsID_annofile,config)
    spend_time = spendTime(start_time)
    print(f"Total Spend time is {spend_time}")

def argument_parser():
    parser = argparse.ArgumentParser(formatter_class=argparse.RawTextHelpFormatter, description='''
HLA-spark is a tool for calling SNPs in HLA genes from NGS-data. 
HLA_spark_merge is designed for merging and annotating SNP results of multiple samples to facilitate the further phenotype-association analysis.
    HLA_spark_merge provides three function modules:
    1: Samples' HLA SNP results integration.
    2: Genetic variants annotation. It annotates and predicts the effects of genetic variants on genes and proteins.
    3. Reference SNP cluster ID (rsID) annotation. It annotates the rsID of the SNP in the dbSNP database.
Examples: 
    hla_spark_merge -v vcf_list_file
    hla_spark_merge -v vcf_list_file -l 1
    hla_spark_merge -v vcf_list_file -l 1,2
    hla_spark_merge -v vcf_list_file -o demo -p demos
''')
    #Required arguments
    required=parser.add_argument_group('Required arguments')
    required.add_argument('-v','--vcf-list-file',help='Input the samples\' VCF files path list. No header is demanded.\nEach row represents a snp.vcf.gz path of a sample.',
                          type=str,default=None,required=True)
    #Options
    parser.add_argument('-o', '--output-dir', type=str, default="hla_spark_merging_results/",
                        help="Directory path for output. It will be auto-created if unexist.\ndefault='hla_spark_merging_results/'")
    parser.add_argument('-p','--prefix-name', type=str,default="multiple_samples",help="The prefix name for output files.\ndefault='multiple_samples'")
    parser.add_argument('-l', '--step-list', type=str, default="1,2,3", help='''Run Steps:
            1 : Samples' HLA SNP results integration
            2 : Genetic variants annotation
            3 : Reference SNP cluster ID (rsID) annotation
            default = 1,2,3
        ''')
    arguments = parser.parse_args()
    return arguments.__dict__

def hla_spark_merge():
    arguments = argument_parser()
    run_hla_spark_merge(**arguments)

if __name__ == '__main__':
    arguments = argument_parser()
    run_hla_spark_merge(**arguments)
