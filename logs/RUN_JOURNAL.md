# Run journal - VH59KT_2

Written automatically by scripts/config.sh. One section per script run.

## record_versions - 2026-12-02 05:57:31

- Host: Rednuerocs, 12 CPUs, 3.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/record_versions_20261202_055731.log`

- **Script finished 2026-12-02 05:57:53 with exit 0**

## record_versions - 2026-12-02 05:58:18

- Host: Rednuerocs, 12 CPUs, 3.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/record_versions_20261202_055818.log`

- **Script finished 2026-12-02 05:58:35 with exit 0**

## record_versions - 2026-12-02 06:26:14

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/record_versions_20261202_062614.log`

- **Script finished 2026-12-02 06:26:41 with exit 0**

## 01_read_qc - 2026-12-02 06:31:23

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/01_read_qc_20261202_063123.log`

- [06:31:23] **NanoPlot on raw nanopore reads**
  - `[bio191-qc]` `NanoPlot --fastq data/raw/ont.fastq.gz --outdir results/01_read_qc/nanoplot_raw --threads 6`
    - exit 0, 0h 01m 02s
- [06:32:25] **Filtlong: drop reads < 1000 bp and keep the best 95% of bases**
  - `[bio191-qc]` `bash -c filtlong\ --min_length\ 1000\ --keep_percent\ 95\ \'data/raw/ont.fastq.gz\'\ \|\ pigz\ -p\ 6\ \>\ \'data/clean/ont_filtered.fastq.gz\'`
    - exit 0, 0h 00m 23s
- [06:32:48] **NanoPlot on filtered nanopore reads**
  - `[bio191-qc]` `NanoPlot --fastq data/clean/ont_filtered.fastq.gz --outdir results/01_read_qc/nanoplot_filtered --threads 6`
    - exit 0, 0h 00m 33s
- [06:33:21] **FastQC on raw Illumina reads**
  - `[bio191-qc]` `fastqc -t 6 data/raw/illumina_R1.fastq.gz data/raw/illumina_R2.fastq.gz -o results/01_read_qc/fastqc_raw`
    - exit 2, 0h 00m 01s
- **Script finished 2026-12-02 06:33:22 with exit 2**

## 01_read_qc - 2026-12-02 06:33:38

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/01_read_qc_20261202_063338.log`

- [06:33:38] **NanoPlot on raw nanopore reads**
  - `[bio191-qc]` `NanoPlot --fastq data/raw/ont.fastq.gz --outdir results/01_read_qc/nanoplot_raw --threads 6`
    - exit 0, 0h 00m 37s
- [06:34:15] **Filtlong: drop reads < 1000 bp and keep the best 95% of bases**
  - `[bio191-qc]` `bash -c filtlong\ --min_length\ 1000\ --keep_percent\ 95\ \'data/raw/ont.fastq.gz\'\ \|\ pigz\ -p\ 6\ \>\ \'data/clean/ont_filtered.fastq.gz\'`
    - exit 0, 0h 00m 22s
- [06:34:37] **NanoPlot on filtered nanopore reads**
  - `[bio191-qc]` `NanoPlot --fastq data/clean/ont_filtered.fastq.gz --outdir results/01_read_qc/nanoplot_filtered --threads 6`
    - exit 0, 0h 00m 32s
- [06:35:09] **FastQC on raw Illumina reads**
  - `[bio191-qc]` `fastqc -t 6 data/raw/illumina_R1.fastq.gz data/raw/illumina_R2.fastq.gz --outdir results/01_read_qc/fastqc_raw`
    - exit 0, 0h 00m 43s
- [06:35:52] **fastp: adapter + quality trimming**
  - `[bio191-qc]` `fastp -i data/raw/illumina_R1.fastq.gz -I data/raw/illumina_R2.fastq.gz -o data/clean/trim_R1.fastq.gz -O data/clean/trim_R2.fastq.gz --detect_adapter_for_pe --length_required 50 --thread 6 -h results/01_read_qc/fastp/fastp.html -j results/01_read_qc/fastp/fastp.json`
    - exit 0, 0h 00m 46s
- [06:36:38] **FastQC on trimmed Illumina reads**
  - `[bio191-qc]` `fastqc -t 6 data/clean/trim_R1.fastq.gz data/clean/trim_R2.fastq.gz --outdir results/01_read_qc/fastqc_trimmed`
    - exit 0, 0h 00m 36s
- [06:37:14] **Read statistics table**
  - `[bio191-qc]` `seqkit stats -a -T -j 6 data/raw/ont.fastq.gz data/clean/ont_filtered.fastq.gz data/raw/illumina_R1.fastq.gz data/raw/illumina_R2.fastq.gz data/clean/trim_R1.fastq.gz data/clean/trim_R2.fastq.gz`
    - exit 0, 0h 00m 30s
- [06:37:44] **Done. Depth = total bases / genome size (~5.6 Mb).**
- **Script finished 2026-12-02 06:37:44 with exit 0**

## 02_p1_flye_medaka - 2026-12-02 06:39:01

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/02_p1_flye_medaka_20261202_063901.log`

- [06:39:01] **Flye --nano-hq**
  - `[bio191-assembly]` `flye --nano-hq data/clean/ont_filtered.fastq.gz --out-dir results/p1_flye/flye --threads 6`
    - exit 0, 0h 06m 01s
- [06:45:02] **Bandage image of the Flye graph**
  - `[bio191-assembly]` `Bandage image results/p1_flye/flye/assembly_graph.gfa figures/p1_flye_graph.png`
    - exit 0, 0h 00m 00s
- [06:45:02] **Medaka long-read polishing (--bacteria model)**
  - `[bio191-medaka]` `medaka_consensus -i data/clean/ont_filtered.fastq.gz -d results/p1_flye/flye/assembly.fasta -o results/p1_flye/medaka --bacteria -t 6 -b 50`
    - exit 0, 1h 43m 37s
- [08:28:41] **Pipeline 1 final assembly: /home/rednuerocs/191/Project/results/p1_flye/p1_flye_medaka.fasta (unpolished draft kept at flye/assembly.fasta)**
- **Script finished 2026-12-02 08:28:41 with exit 0**

## 02b_structure_check - 2026-12-02 08:29:01

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/02b_structure_check_20261202_082901.log`

- [08:29:01] **Integrated model = first-run contig_1; locate the element (Flye --nano-hq contig_4) in it**
  - `[bio191-qc]` `seqkit grep -p contig_1 archive/first_run/flye/assembly.fasta -o results/p1_flye/structure_check/integrated_ref.fasta`
    - exit 0, 0h 00m 02s
  - `[bio191-qc]` `seqkit grep -p contig_4 results/p1_flye/flye/assembly.fasta -o results/p1_flye/structure_check/element.fasta`
    - exit 0, 0h 00m 02s
  - `[bio191-medaka]` `bash -c minimap2\ -c\ -x\ asm5\ \'results/p1_flye/structure_check/integrated_ref.fasta\'\ \'results/p1_flye/structure_check/element.fasta\'\ \>\ \'results/p1_flye/structure_check/element_vs_integrated.paf\'`
    - exit 0, 0h 00m 01s
- [08:29:06] **Map filtered ONT reads to the integrated model (primary + supplementary alignments)**
  - `[bio191-medaka]` `bash -c minimap2\ -x\ map-ont\ --secondary=no\ -t\ 6\ \'results/p1_flye/structure_check/integrated_ref.fasta\'\ \'data/clean/ont_filtered.fastq.gz\'\ \>\ \'results/p1_flye/structure_check/reads_vs_integrated.paf\'`
    - exit 0, 0h 00m 18s
- [08:29:24] **Count reads per structure**
  - `[bio191-plots]` `python scripts/junction_reads.py results/p1_flye/structure_check/reads_vs_integrated.paf 1505893 1624515 report/tables/element_junction_reads.tsv`
    - exit 0, 0h 00m 00s
- [08:29:24] **Done: report/tables/element_junction_reads.tsv**
- **Script finished 2026-12-02 08:29:24 with exit 0**

## 03_p2_polypolish - 2026-12-02 08:29:24

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/03_p2_polypolish_20261202_082924.log`

- [08:29:24] **BWA index + align each mate separately with -a (all alignments, needed by Polypolish)**
  - `[bio191-assembly]` `bwa index results/p2_polypolish/draft.fasta`
    - exit 0, 0h 00m 02s
  - `[bio191-assembly]` `bash -c bwa\ mem\ -t\ 6\ -a\ \'results/p2_polypolish/draft.fasta\'\ \'data/clean/trim_R1.fastq.gz\'\ \>\ \'results/p2_polypolish/aln_1.sam\'`
    - exit 0, 0h 02m 31s
  - `[bio191-assembly]` `bash -c bwa\ mem\ -t\ 6\ -a\ \'results/p2_polypolish/draft.fasta\'\ \'data/clean/trim_R2.fastq.gz\'\ \>\ \'results/p2_polypolish/aln_2.sam\'`
    - exit 0, 0h 02m 35s
- [08:34:32] **Polypolish filter + polish**
  - `[bio191-assembly]` `polypolish filter --in1 results/p2_polypolish/aln_1.sam --in2 results/p2_polypolish/aln_2.sam --out1 results/p2_polypolish/filt_1.sam --out2 results/p2_polypolish/filt_2.sam`
    - exit 0, 2h 08m 17s
  - `[bio191-assembly]` `bash -c polypolish\ polish\ \'results/p2_polypolish/draft.fasta\'\ \'results/p2_polypolish/filt_1.sam\'\ \'results/p2_polypolish/filt_2.sam\'\ \>\ \'results/p2_polypolish/polypolish.fasta\'`
    - exit 0, 0h 01m 33s
- [10:44:22] **Removing the 4 large SAM files (~12 GB; re-creatable from this script)**
- [10:44:23] **Pipeline 2 final assembly: /home/rednuerocs/191/Project/results/p2_polypolish/p2_flye_polypolish.fasta**
- **Script finished 2026-12-02 10:44:23 with exit 0**

## 02c_p1b_flye_raw - 2026-12-02 10:45:09

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-raw
- Console log: `logs/02c_p1b_flye_raw_20261202_104509.log`

- [10:45:09] **Flye --nano-raw**
  - `[bio191-assembly]` `flye --nano-raw data/clean/ont_filtered.fastq.gz --out-dir results/p1b_flye_raw/flye --threads 6`
    - exit 0, 1h 26m 59s
- [12:12:08] **Bandage image of the Flye graph**
  - `[bio191-assembly]` `Bandage image results/p1b_flye_raw/flye/assembly_graph.gfa figures/p1b_flye_raw_graph.png`
    - exit 0, 0h 00m 01s
- [12:12:09] **Medaka long-read polishing (--bacteria model)**
  - `[bio191-medaka]` `medaka_consensus -i data/clean/ont_filtered.fastq.gz -d results/p1b_flye_raw/flye/assembly.fasta -o results/p1b_flye_raw/medaka --bacteria -t 6 -b 50`
    - exit 0, 2h 14m 09s
- [14:26:18] **Pipeline 1b final assembly: /home/rednuerocs/191/Project/results/p1b_flye_raw/p1b_flye_raw_medaka.fasta (unpolished draft kept at flye/assembly.fasta)**
- **Script finished 2026-12-02 14:26:18 with exit 0**

## 03b_p2b_polypolish - 2026-12-02 14:26:18

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/03b_p2b_polypolish_20261202_142618.log`

- [14:26:18] **BWA index + align each mate separately with -a (all alignments, needed by Polypolish)**
  - `[bio191-assembly]` `bwa index results/p2b_polypolish_raw/draft.fasta`
    - exit 0, 0h 00m 02s
  - `[bio191-assembly]` `bash -c bwa\ mem\ -t\ 6\ -a\ \'results/p2b_polypolish_raw/draft.fasta\'\ \'data/clean/trim_R1.fastq.gz\'\ \>\ \'results/p2b_polypolish_raw/aln_1.sam\'`
- **Script finished 2026-12-02 14:28:30 with exit 0**

## 02d_p1c_integrated_medaka - 2026-12-02 14:29:11

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/02d_p1c_integrated_medaka_20261202_142911.log`

- [14:29:11] **Medaka long-read polishing of the first-run integrated assembly (--bacteria model)**
  - `[bio191-medaka]` `medaka_consensus -i data/clean/ont_filtered.fastq.gz -d results/p1c_integrated/draft_first_run_flye.fasta -o results/p1c_integrated/medaka --bacteria -t 6 -b 50`
    - exit 0, 2h 23m 45s
- [16:52:56] **Pipeline 1c final assembly: /home/rednuerocs/191/Project/results/p1c_integrated/p1c_integrated_medaka.fasta**
- **Script finished 2026-12-02 16:52:56 with exit 0**

## 03c_p2c_polypolish - 2026-12-02 16:52:56

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/03c_p2c_polypolish_20261202_165256.log`

- [16:52:56] **BWA index + align each mate separately with -a (all alignments, needed by Polypolish)**
  - `[bio191-assembly]` `bwa index results/p2c_polypolish_integrated/draft.fasta`
    - exit 0, 0h 00m 01s
  - `[bio191-assembly]` `bash -c bwa\ mem\ -t\ 6\ -a\ \'results/p2c_polypolish_integrated/draft.fasta\'\ \'data/clean/trim_R1.fastq.gz\'\ \>\ \'results/p2c_polypolish_integrated/aln_1.sam\'`
    - exit 0, 0h 03m 21s
  - `[bio191-assembly]` `bash -c bwa\ mem\ -t\ 6\ -a\ \'results/p2c_polypolish_integrated/draft.fasta\'\ \'data/clean/trim_R2.fastq.gz\'\ \>\ \'results/p2c_polypolish_integrated/aln_2.sam\'`
    - exit 0, 0h 03m 17s
- [16:59:35] **Polypolish filter + polish**
  - `[bio191-assembly]` `polypolish filter --in1 results/p2c_polypolish_integrated/aln_1.sam --in2 results/p2c_polypolish_integrated/aln_2.sam --out1 results/p2c_polypolish_integrated/filt_1.sam --out2 results/p2c_polypolish_integrated/filt_2.sam`
- **Script finished 2026-12-02 17:35:29 with exit 0**

## 04_p3_spades - 2026-12-02 17:36:21

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/04_p3_spades_20261202_173621.log`

- [17:36:21] **SPAdes --isolate (memory cap 5 GB, 6 threads)**
  - `[bio191-spades]` `spades.py --isolate -1 data/clean/trim_R1.fastq.gz -2 data/clean/trim_R2.fastq.gz -o results/p3_spades/spades -t 6 --memory 5`
    - exit 0, 0h 33m 18s
  - `[bio191-assembly]` `Bandage image results/p3_spades/spades/assembly_graph_with_scaffolds.gfa figures/p3_spades_graph.png`
    - exit 0, 0h 00m 02s
- [18:09:41] **Keeping contigs >= 1 kb for QC/annotation (QUAST also reports all contigs)**
  - `[bio191-qc]` `seqkit seq -m 1000 results/p3_spades/spades/contigs.fasta`
    - exit 0, 0h 00m 00s
  - `[bio191-qc]` `seqkit stats -a results/p3_spades/spades/contigs.fasta results/p3_spades/p3_spades.fasta`
    - exit 0, 0h 00m 00s
- [18:09:41] **Pipeline 3 final assembly: /home/rednuerocs/191/Project/results/p3_spades/p3_spades.fasta**
- **Script finished 2026-12-02 18:09:41 with exit 0**

## 05_p4_unicycler - 2026-12-02 18:09:41

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/05_p4_unicycler_20261202_180941.log`

- [18:09:41] **Unicycler hybrid (SPAdes memory cap 5 GB, 6 threads)**
  - `[bio191-unicycler]` `unicycler -1 data/clean/trim_R1.fastq.gz -2 data/clean/trim_R2.fastq.gz -l data/clean/ont_filtered.fastq.gz -o results/p4_unicycler/unicycler --threads 6 --spades_options --memory\ 5 --keep 1`
    - exit 0, 3h 25m 06s
  - `[bio191-assembly]` `Bandage image results/p4_unicycler/unicycler/assembly.gfa figures/p4_unicycler_graph.png`
    - exit 0, 0h 00m 01s
- [21:34:48] **Pipeline 4 final assembly: /home/rednuerocs/191/Project/results/p4_unicycler/p4_unicycler.fasta (circular=true marks closed replicons)**
- **Script finished 2026-12-02 21:34:48 with exit 0**

## 06_assembly_qc - 2026-12-02 21:34:48

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/06_assembly_qc_20261202_213448.log`

- [21:34:49] **QUAST on 4 assemblies**
  - `[bio191-quast]` `quast.py results/qc_compare/assemblies/p1_flye_medaka.fasta results/qc_compare/assemblies/p2_flye_polypolish.fasta results/qc_compare/assemblies/p3_spades.fasta results/qc_compare/assemblies/p4_unicycler.fasta -l p1_flye_medaka\,p2_flye_polypolish\,p3_spades\,p4_unicycler -o results/qc_compare/quast --threads 6`
    - exit 0, 0h 00m 05s
- [21:34:54] **BUSCO (auto-lineage-prok)**
  - `[bio191-busco]` `busco -i results/qc_compare/assemblies/p1_flye_medaka.fasta -m genome --auto-lineage-prok -o p1_flye_medaka --out_path results/qc_compare/busco -c 6 --download_path databases/busco_downloads -f`
    - exit 1, 0h 00m 41s
- **Script finished 2026-12-02 21:35:35 with exit 1**

## 06_assembly_qc - 2026-12-02 21:36:05

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=4 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/06_assembly_qc_20261202_213605.log`

- [21:36:05] **QUAST on 4 assemblies**
  - `[bio191-quast]` `quast.py results/qc_compare/assemblies/p1_flye_medaka.fasta results/qc_compare/assemblies/p2_flye_polypolish.fasta results/qc_compare/assemblies/p3_spades.fasta results/qc_compare/assemblies/p4_unicycler.fasta -l p1_flye_medaka\,p2_flye_polypolish\,p3_spades\,p4_unicycler -o results/qc_compare/quast --threads 4`
    - exit 0, 0h 00m 03s
- [21:36:08] **BUSCO (auto-lineage-prok)**
  - `[bio191-busco]` `busco -i results/qc_compare/assemblies/p1_flye_medaka.fasta -m genome --auto-lineage-prok -o p1_flye_medaka --out_path results/qc_compare/busco -c 4 --download_path databases/busco_downloads -f`
    - exit 1, 0h 00m 23s
- **Script finished 2026-12-02 21:36:31 with exit 1**

## 06_assembly_qc - 2026-12-02 21:38:31

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/06_assembly_qc_20261202_213831.log`

- [21:38:32] **QUAST on 4 assemblies**
  - `[bio191-quast]` `quast.py results/qc_compare/assemblies/p1_flye_medaka.fasta results/qc_compare/assemblies/p2_flye_polypolish.fasta results/qc_compare/assemblies/p3_spades.fasta results/qc_compare/assemblies/p4_unicycler.fasta -l p1_flye_medaka\,p2_flye_polypolish\,p3_spades\,p4_unicycler -o results/qc_compare/quast --threads 6`
    - exit 0, 0h 00m 03s
- [21:38:35] **BUSCO (auto-lineage-prok)**
  - `[bio191-busco]` `busco -i results/qc_compare/assemblies/p1_flye_medaka.fasta -m genome --auto-lineage-prok -o p1_flye_medaka --out_path results/qc_compare/busco -c 6 --download_path databases/busco_downloads -f`
    - exit 0, 0h 02m 41s
  - `[bio191-busco]` `busco -i results/qc_compare/assemblies/p2_flye_polypolish.fasta -m genome --auto-lineage-prok -o p2_flye_polypolish --out_path results/qc_compare/busco -c 6 --download_path databases/busco_downloads -f`
    - exit 0, 0h 02m 12s
  - `[bio191-busco]` `busco -i results/qc_compare/assemblies/p3_spades.fasta -m genome --auto-lineage-prok -o p3_spades --out_path results/qc_compare/busco -c 6 --download_path databases/busco_downloads -f`
    - exit 0, 0h 02m 13s
  - `[bio191-busco]` `busco -i results/qc_compare/assemblies/p4_unicycler.fasta -m genome --auto-lineage-prok -o p4_unicycler --out_path results/qc_compare/busco -c 6 --download_path databases/busco_downloads -f`
    - exit 0, 0h 01m 51s
- [21:47:32] **CheckM2 (database downloaded once into databases/checkm2)**
  - `[bio191-checkm2]` `checkm2 database --download --path databases/checkm2`
    - exit 0, 0h 18m 51s
  - `[bio191-checkm2]` `checkm2 predict -i results/qc_compare/assemblies -x fasta -o results/qc_compare/checkm2 --threads 6 --database_path databases/checkm2/CheckM2_database/uniref100.KO.1.dmnd --force`
    - exit 0, 0h 21m 35s
- [22:27:58] **Comparison table + heatmap**
  - `[bio191-plots]` `python scripts/compare_assemblies.py results/qc_compare report/tables/assembly_comparison.tsv figures/assembly_qc_heatmap.png`
    - exit 0, 0h 00m 02s
- [22:28:00] **All QC tools finished**
- **Script finished 2026-12-02 22:28:00 with exit 0**

## 08_prepare_final - 2026-12-02 22:43:18

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/08_prepare_final_20261202_224318.log`

- [22:43:18] **Final assembly = p2_flye_polypolish; renaming contigs to VH59KT_2_contig_N**
  - `[bio191-qc]` `seqkit replace -p \^\(\\S+\).\*\$ -r VH59KT_2_contig_\{nr\} results/qc_compare/assemblies/p2_flye_polypolish.fasta`
    - exit 0, 0h 00m 00s
  - `[bio191-qc]` `seqkit fx2tab -n -l -g results/final/VH59KT_2_final.fasta`
    - exit 0, 0h 00m 00s
  - `[bio191-qc]` `seqkit stats -a results/final/VH59KT_2_final.fasta`
    - exit 0, 0h 00m 00s
- [22:43:18] **Upload this file to MiGA, Bakta web and BV-BRC: results/final/VH59KT_2_final.fasta**
- **Script finished 2026-12-02 22:43:18 with exit 0**

## 08_prepare_final - 2026-12-02 22:43:26

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/08_prepare_final_20261202_224326.log`

- [22:43:26] **Final assembly = p2_flye_polypolish; sorting by length (largest first) and renaming contigs to VH59KT_2_contig_N**
  - `[bio191-qc]` `bash -c seqkit\ sort\ --by-length\ --reverse\ \'results/qc_compare/assemblies/p2_flye_polypolish.fasta\'\ \|\ seqkit\ replace\ -p\ \'\^\(\\S+\).\*\$\'\ -r\ \'VH59KT_2_contig_\{nr\}\'\ \>\ \'results/final/VH59KT_2_final.fasta\'`
    - exit 0, 0h 00m 00s
  - `[bio191-qc]` `seqkit fx2tab -n -l -g results/final/VH59KT_2_final.fasta`
    - exit 0, 0h 00m 00s
  - `[bio191-qc]` `seqkit stats -a results/final/VH59KT_2_final.fasta`
    - exit 0, 0h 00m 00s
- [22:43:26] **Upload this file to MiGA, Bakta web and BV-BRC: results/final/VH59KT_2_final.fasta**
- **Script finished 2026-12-02 22:43:26 with exit 0**

## 07_get_reference - 2026-12-02 23:13:31

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/07_get_reference_20261202_231331.log`

- [23:13:31] **Downloading reference GCF_015910705.1 from NCBI Datasets**
  - `[bio191-quast]` `datasets download genome accession GCF_015910705.1 --include genome --filename databases/reference/ref.zip`
    - exit 0, 0h 00m 04s
- [23:13:35] **Reference ready at databases/reference/ref.fna. Now re-run: bash scripts/06_assembly_qc.sh**
- **Script finished 2026-12-02 23:13:35 with exit 0**

## 06_assembly_qc - 2026-12-02 23:13:35

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/06_assembly_qc_20261202_231335.log`

- [23:13:35] **QUAST on 4 assemblies**
  - `[bio191-quast]` `quast.py results/qc_compare/assemblies/p1_flye_medaka.fasta results/qc_compare/assemblies/p2_flye_polypolish.fasta results/qc_compare/assemblies/p3_spades.fasta results/qc_compare/assemblies/p4_unicycler.fasta -l p1_flye_medaka\,p2_flye_polypolish\,p3_spades\,p4_unicycler -r databases/reference/ref.fna -o results/qc_compare/quast --threads 6`
    - exit 0, 0h 00m 09s
- [23:13:44] **BUSCO (burkholderiaceae_odb12)**
  - `[bio191-busco]` `busco -i results/qc_compare/assemblies/p1_flye_medaka.fasta -m genome -l burkholderiaceae_odb12 -o p1_flye_medaka --out_path results/qc_compare/busco -c 6 --download_path databases/busco_downloads -f`
    - exit 1, 0h 00m 48s
  - `[bio191-busco]` `busco -i results/qc_compare/assemblies/p2_flye_polypolish.fasta -m genome -l burkholderiaceae_odb12 -o p2_flye_polypolish --out_path results/qc_compare/busco -c 6 --download_path databases/busco_downloads -f`
    - exit 0, 0h 00m 29s
  - `[bio191-busco]` `busco -i results/qc_compare/assemblies/p3_spades.fasta -m genome -l burkholderiaceae_odb12 -o p3_spades --out_path results/qc_compare/busco -c 6 --download_path databases/busco_downloads -f`
    - exit 0, 0h 00m 29s
  - `[bio191-busco]` `busco -i results/qc_compare/assemblies/p4_unicycler.fasta -m genome -l burkholderiaceae_odb12 -o p4_unicycler --out_path results/qc_compare/busco -c 6 --download_path databases/busco_downloads -f`
    - exit 0, 0h 00m 23s
- [23:15:53] **CheckM2 (database downloaded once into databases/checkm2)**
  - `[bio191-checkm2]` `checkm2 predict -i results/qc_compare/assemblies -x fasta -o results/qc_compare/checkm2 --threads 6 --database_path databases/checkm2/CheckM2_database/uniref100.KO.1.dmnd --force`
    - exit 0, 0h 24m 07s
- [23:40:00] **skani ANI of each assembly vs the reference**
  - `[bio191-quast]` `skani dist -r databases/reference/ref.fna -q results/qc_compare/assemblies/p1_flye_medaka.fasta results/qc_compare/assemblies/p2_flye_polypolish.fasta results/qc_compare/assemblies/p3_spades.fasta results/qc_compare/assemblies/p4_unicycler.fasta -t 6`
    - exit 0, 0h 00m 00s
- [23:40:00] **Comparison table + heatmap**
  - `[bio191-plots]` `python scripts/compare_assemblies.py results/qc_compare report/tables/assembly_comparison.tsv figures/assembly_qc_heatmap.png`
    - exit 0, 0h 00m 02s
- [23:40:02] **Finished with failures: BUSCO:p1_flye_medaka**
- **Script finished 2026-12-02 23:40:02 with exit 1**

## 09_gene_searches - 2026-12-02 23:40:29

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/09_gene_searches_20261202_234029.log`

- [23:40:29] **AMRFinderPlus database update**
  - `[bio191-annot]` `amrfinder -u`
    - exit 0, 0h 00m 48s
- [23:41:17] **AMRFinderPlus (--plus)**
  - `[bio191-annot]` `amrfinder -p results/annotation/bakta_web/VH59KT_2.faa -n results/annotation/bakta_web/VH59KT_2.fna -g results/annotation/bakta_web/VH59KT_2.gff3 --annotation_format bakta --plus --threads 6 -o results/annotation/gene_searches/amrfinder.tsv`

## rerun_busco - 2026-12-02 23:41:33

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/rerun_busco_20261202_234133.log`

- [23:41:33] **BUSCO re-run for p1_flye_medaka (burkholderiaceae_odb12)**
  - `[bio191-busco]` `busco -i results/qc_compare/assemblies/p1_flye_medaka.fasta -m genome -l burkholderiaceae_odb12 -o p1_flye_medaka --out_path results/qc_compare/busco -c 6 --download_path databases/busco_downloads -f`
    - exit 0, 0h 00m 23s
- [23:41:40] **ABRicate: VFDB (virulence) and CARD (resistance, cross-check)**
  - `[bio191-annot]` `bash -c abricate\ --db\ vfdb\ \'results/annotation/bakta_web/VH59KT_2.fna\'\ \>\ \'results/annotation/gene_searches/vfdb.tsv\'`
    - exit 0, 0h 00m 14s
  - `[bio191-annot]` `bash -c abricate\ --db\ card\ \'results/annotation/bakta_web/VH59KT_2.fna\'\ \>\ \'results/annotation/gene_searches/card.tsv\'`
    - exit 0, 0h 00m 27s
- [23:42:00] **Comparison table + heatmap**
  - `[bio191-plots]` `python scripts/compare_assemblies.py results/qc_compare report/tables/assembly_comparison.tsv figures/assembly_qc_heatmap.png`
    - exit 0, 0h 00m 02s
- **Script finished 2026-12-02 23:42:02 with exit 0**
    - exit 0, 0h 00m 18s
- [23:42:12] **mlst (detects the scheme automatically; '-' means no scheme for this species)**
  - `[bio191-annot]` `bash -c mlst\ \'results/annotation/bakta_web/VH59KT_2.fna\'\ \>\ \'results/annotation/gene_searches/mlst.tsv\'`
    - exit 0, 0h 00m 03s
- [23:42:15] **Done: results/annotation/gene_searches/**
- **Script finished 2026-12-02 23:42:15 with exit 0**

## 10_annotation_summary - 2026-12-02 23:42:15

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/10_annotation_summary_20261202_234215.log`

- [23:42:15] **Feature summary, functional annotation table, COG counts (Bakta) + RASTk comparison**
  - `[bio191-plots]` `python scripts/summarize_annotation.py results/annotation/bakta_web report/tables results/annotation/rastk`
    - exit 0, 0h 00m 00s
- [23:42:15] **Circular genome map from the Bakta GenBank file**
  - `[bio191-plots]` `python scripts/genome_map.py results/annotation/bakta_web/VH59KT_2.gbff figures/genome_map.png`
    - exit 0, 0h 00m 05s
- [23:42:20] **Done: report/tables/ and figures/genome_map.png**
- **Script finished 2026-12-02 23:42:20 with exit 0**

## build_report - 2026-12-03 00:04:57

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/build_report_20261203_000457.log`

- [00:04:57] **pandoc: report.md -> Word (figures embedded, table of contents)**
  - `[bio191-report]` `pandoc report/report.md --from markdown --to docx --toc --toc-depth=2 --resource-path=report -o report/BIO191_capstone_report_draft.docx`
    - exit 0, 0h 00m 01s
- [00:04:58] **Report draft: report/BIO191_capstone_report_draft.docx**
- **Script finished 2026-12-03 00:04:58 with exit 0**

## af_foldseek_dbs - 2026-12-03 19:57:38

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/af_foldseek_dbs_20261203_195738.log`

- [19:57:38] **Download Foldseek DB: PDB**
  - `[bio191-structure]` `foldseek databases PDB databases/foldseek/pdb databases/foldseek/tmp_pdb --threads 6`

## af_prepare - 2026-12-03 19:59:53

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/af_prepare_20261203_195953.log`

- [19:59:53] **AlphaFold ext: select target proteins (tier A = mobile element, tier B = longest hypotheticals)**
  - `[bio191-structure]` `python scripts/extras/alphafold/af_select_targets.py results/annotation/bakta_web/VH59KT_2.tsv results/annotation/bakta_web/VH59KT_2.faa results/structure 25 100 1000`
    - exit 0, 0h 00m 01s
- [19:59:54] **AlphaFold ext: look up AlphaFold DB models of UniRef100/UniRef90 cluster members**
  - `[bio191-structure]` `python scripts/extras/alphafold/af_fetch_afdb.py results/structure/targets.tsv results/structure/targets.faa results/structure`
    - exit 0, 0h 02m 30s
- [20:00:09] **Download Foldseek DB: Alphafold/Swiss-Prot**
  - `[bio191-structure]` `foldseek databases Alphafold/Swiss-Prot databases/foldseek/afsp databases/foldseek/tmp_afsp --threads 6`
    - exit 0, 0h 00m 16s
- [20:00:10] **Next: run ColabFold on results/structure/colabfold_input/ (GUIDE.md, Part 10)**
- **Script finished 2026-12-03 20:00:10 with exit 0**
    - exit 0, 0h 01m 31s
- **Script finished 2026-12-03 20:01:41 with exit 0**

## af_analyze - 2026-12-03 20:10:24

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/af_analyze_20261203_201024.log`

- [20:10:24] **AlphaFold ext: collect one model per target (ColabFold first, else AFDB homolog) and score pLDDT**
  - `[bio191-structure]` `python scripts/extras/alphafold/af_collect_models.py results/structure/targets.tsv results/structure/afdb_lookup.tsv results/structure/colabfold_output results/structure`
    - exit 0, 0h 00m 00s
- [20:10:24] **AlphaFold ext: Foldseek search of the models against pdb**
  - `[bio191-structure]` `foldseek easy-search results/structure/models databases/foldseek/pdb results/structure/foldseek_pdb.tsv results/structure/tmp_foldseek --format-mode 4 --format-output query\,target\,theader\,fident\,prob\,evalue\,qtmscore\,ttmscore\,qcov\,tcov -e 0.01 --threads 6 --split-memory-limit 3G`
    - exit 0, 0h 00m 14s
- [20:10:38] **AlphaFold ext: Foldseek search of the models against afsp**
  - `[bio191-structure]` `foldseek easy-search results/structure/models databases/foldseek/afsp results/structure/foldseek_afsp.tsv results/structure/tmp_foldseek --format-mode 4 --format-output query\,target\,theader\,fident\,prob\,evalue\,qtmscore\,ttmscore\,qcov\,tcov -e 0.01 --threads 6 --split-memory-limit 3G`
    - exit 0, 0h 01m 12s
- [20:11:50] **AlphaFold ext: evidence table and pLDDT figure**
  - `[bio191-structure]` `python scripts/extras/alphafold/af_structure_table.py results/structure/model_confidence.tsv results/structure/foldseek_hits.tsv report/tables/structure/structure_predictions.tsv figures/structure_plddt.png`
    - exit 0, 0h 00m 05s
- [20:11:55] **Done: report/tables/structure/structure_predictions.tsv, figures/structure_plddt.png**
- **Script finished 2026-12-03 20:11:55 with exit 0**

## ss_compare - 2026-12-04 02:54:58

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/ss_compare_20261204_025458.log`

- [02:54:58] **Same-strain ext: download the published Bu-D11 genome (GCA_058934665.1)**
  - `[bio191-quast]` `datasets download genome accession GCA_058934665.1 --include genome --filename databases/reference_same_strain/ref.zip`
    - exit 0, 0h 00m 09s
- [02:55:07] **Same-strain ext: QUAST of the four core assemblies vs the published Bu-D11 genome**
  - `[bio191-quast]` `quast.py results/p1_flye/p1_flye_medaka.fasta results/p2_polypolish/p2_flye_polypolish.fasta results/p3_spades/p3_spades.fasta results/p4_unicycler/p4_unicycler.fasta -l p1_flye_medaka\,p2_flye_polypolish\,p3_spades\,p4_unicycler -r databases/reference_same_strain/bud11_published.fna -o results/extras/same_strain/quast --threads 6`
    - exit 0, 0h 00m 10s
- [02:55:18] **Same-strain ext: skani ANI of each assembly vs the published genome**
  - `[bio191-quast]` `skani dist -r databases/reference_same_strain/bud11_published.fna -q results/p1_flye/p1_flye_medaka.fasta results/p2_polypolish/p2_flye_polypolish.fasta results/p3_spades/p3_spades.fasta results/p4_unicycler/p4_unicycler.fasta -t 6`
    - exit 0, 0h 00m 00s
- [02:55:18] **Same-strain ext: where each final contig sits in the published genome (minimap2 asm5)**
  - `[bio191-quast]` `minimap2 -x asm5 -t 6 databases/reference_same_strain/bud11_published.fna results/final/VH59KT_2_final.fasta`
    - exit 0, 0h 00m 00s
- [02:55:18] **Same-strain ext: summary tables**
  - `[bio191-plots]` `python scripts/extras/same_strain/ss_summarize.py results/extras/same_strain report/tables/extras/same_strain_comparison.tsv report/tables/extras/same_strain_contig_placement.tsv`
    - exit 0, 0h 00m 00s
- [02:55:18] **Done: report/tables/extras/same_strain_comparison.tsv, same_strain_contig_placement.tsv**
- **Script finished 2026-12-04 02:55:18 with exit 0**

## build_report - 2026-12-04 03:36:53

- Host: Rednuerocs, 8 CPUs, 5.8Gi RAM visible to WSL
- Settings: THREADS=6 MEM_GB=5 FLYE_MODE=--nano-hq
- Console log: `logs/build_report_20261204_033653.log`

- [03:36:54] **pandoc: report.md -> Word (figures embedded, table of contents)**
  - `[bio191-report]` `pandoc report/report.md --from markdown --to docx --toc --toc-depth=2 --resource-path=report -o report/BIO191_capstone_report_draft.docx`
    - exit 0, 0h 00m 00s
- [03:36:54] **Report draft: report/BIO191_capstone_report_draft.docx**
- **Script finished 2026-12-04 03:36:54 with exit 0**
