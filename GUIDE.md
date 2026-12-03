# BIO191 Capstone Guide: VH59KT_2 (Bud11), from reads to an annotated genome

This guide takes sample **VH59KT_2_sample_2_Bud11** through the capstone instructions
(*BIO_ABT 191 Capstone Project*). It assembles the genome with the **four pipelines** from the
course handout *From Reads to an Annotated Genome* (`BIO191_assembly_pipelines.html`), picks the best
assembly by QC, identifies the organism with MiGA, annotates it with Bakta (web) and RASTk (BV-BRC),
and produces the tables and figures for the report.

Everything runs from scripts in `scripts/`. Settings live in one file, `scripts/config.sh`.
Every script records what it did in `logs/` (see [Logging](#logging-every-step)), so the Methods
section of the report can be written from the logs.

---

## Contents

0. [What changed from the handout](#0-what-changed-from-the-handout)
1. [One-time setup](#1-one-time-setup)
2. [Part 1: Read QC (all pipelines)](#part-1-read-qc-shared-by-all-pipelines)
3. [Part 2: Pipeline 1, long reads only](#part-2-pipeline-1-long-reads-only-flye--medaka)
4. [Part 3: Pipeline 2, long-read-first hybrid](#part-3-pipeline-2-long-read-first-hybrid-flye--medaka--polypolish)
5. [Part 4: Pipeline 3, short reads only](#part-4-pipeline-3-short-reads-only-spades)
6. [Part 5: Pipeline 4, short-read-first hybrid](#part-5-pipeline-4-short-read-first-hybrid-unicycler)
7. [Part 6: Compare the four assemblies and pick the final one](#part-6-compare-the-assemblies-and-pick-the-final-genome)
8. [Part 7: Identify the organism (MiGA TypeMat) and re-run QC with a reference](#part-7-identify-the-organism-with-miga-typemat)
9. [Part 8: Annotation (Bakta web + RASTk on BV-BRC)](#part-8-annotation-bakta-web-and-rastk)
10. [Part 9: Resistance, virulence and typing](#part-9-resistance-virulence-and-typing)
11. [Part 10: Tables and figures](#part-10-tables-and-figures)
12. [Part 11: Writing the report](#part-11-writing-the-report)
13. [Troubleshooting](#troubleshooting)
14. [Deliverables checklist](#deliverables-checklist)

### The workflow at a glance

```text
                      ┌── P1  Filtlong ─> Flye --nano-hq ─> Medaka ───────────────┐
ONT reads ─ NanoPlot ─┤                                                           │
                      └── P2  (P1 result) ─> BWA mem -a ─> Polypolish ────────────┤
Illumina ─ FastQC ─ fastp ┤                                                       ├─> QUAST + BUSCO + CheckM2
                      ├── P3  SPAdes --isolate ───────────────────────────────────┤   ─> comparison heatmap
                      └── P4  Unicycler (Illumina graph + ONT bridges) ───────────┘   ─> choose FINAL
                                                                                         │
     MiGA TypeMat (species) ─> reference genome ─> QUAST -r, BUSCO lineage ─> confirm FINAL
                                                                                         │
     Bakta web ─┬─> AMRFinderPlus · ABRicate (VFDB, CARD) · mlst                         │
     RASTk ─────┴─> feature summary · functional table · COG counts · genome map ─> report
```

### Folder layout

| Path | What it holds | In git? |
|---|---|---|
| `ont and illumina reads (from FIC)/` | Original reads (never modified) | No |
| `data/raw/` | Short-name symlinks: `ont.fastq.gz`, `illumina_R1/R2.fastq.gz` | No |
| `data/clean/` | `ont_filtered.fastq.gz`, `trim_R1/R2.fastq.gz` | No |
| `envs/` | One conda environment file per tool group | Yes |
| `scripts/` | Pipeline scripts, numbered in run order, plus `config.sh` | Yes |
| `results/01_read_qc/` | NanoPlot, FastQC, fastp reports | Reports only |
| `results/p1_flye/` … `results/p4_unicycler/` | One folder per pipeline | Final FASTA and key reports |
| `results/qc_compare/` | QUAST, BUSCO, CheckM2, skani | Summaries |
| `results/final/` | The chosen genome, ready to upload | Yes |
| `results/annotation/` | Bakta web, RASTk, MiGA downloads; gene searches | Yes |
| `databases/` | BUSCO, CheckM2, AMRFinder, reference genome | No |
| `figures/`, `report/tables/` | Report figures and tables | Yes |
| `logs/` | `RUN_JOURNAL.md` (in git) + full console logs (`*.log`, not in git) | Journal only |
| `archive/first_run/` | The earlier Flye + Polypolish run (November), kept for reference | Yes |

---

## 0. What changed from the handout

The handout was written for the class dataset (Salmonella ATCC 14028, old Q12 MinION reads, 50×
subsampled reads, 32 GB-class lab computers). Our data and computer are different, so these
adaptations apply everywhere below:

| Handout | This project | Why |
|---|---|---|
| Reads subsampled to 50× | **No subsampling.** Full data: ~58× ONT (325 Mb), ~370× Illumina (2.1 Gb) | Instructed to skip subsampling. Costs more RAM and time, mainly for SPAdes/Unicycler. |
| MiSeq 2 × 251 bp | NovaSeq-class 2 × 151 bp (`LH00941`) | Different instrument; same fastp settings still fit. |
| `flye --nano-raw` | **`flye --nano-hq`** | Our reads are R10.4.1, Dorado SUP v4.3.0 (mean Q21, 82% > Q20). The handout itself says to use `--nano-hq` for this kind of data. |
| Medaka "optional, own data only" | **Medaka is run** (`--bacteria`) | The read headers record the basecaller (`dna_r10.4.1_e8.2_400bps_sup@v4.3.0`), so a matching model exists. Wick et al. 2023 order: Flye → Medaka → Polypolish. |
| Pipeline 2 polishes the raw Flye draft | Pipeline 2 polishes the **Medaka** consensus from Pipeline 1 | Same reason. |
| Reference GCF_028596185.1 (Salmonella) for `QUAST -r` | **No reference at first.** After MiGA names the species, the closest type strain is downloaded (`07_get_reference.sh`) | The organism is unknown. A type strain is a *different strain*, so indel/mismatch counts against it are a relative comparison only. |
| BUSCO `enterobacterales_odb10` | `--auto-lineage-prok` first, then the lineage matching MiGA's answer | Our genome is ~66.7% GC with two large replicons, not an enterobacterium. |
| (none) | **CheckM2** added | Reference-free completeness and contamination, standard for isolate genomes. |
| Bakta local, `--db-light`, `--genus Salmonella` | **Bakta web** (full database), genus/species from MiGA | Chosen to avoid the 1.4–70 GB local database and to get the full functional annotation (COG/EC/GO). |
| (none) | **RASTk on BV-BRC** and **MiGA TypeMat** (web) | Required by the capstone instructions. |
| AMRFinder `--organism Salmonella` | `--organism` only if MiGA's species is supported (`amrfinder -l`) | Unknown organism. |
| `-t 8` threads | `THREADS=6`, `MEM_GB=5`, WSL capped at 6 GB RAM + 24 GB swap | 8 GB laptop. |
| Bandage GUI images | `Bandage image` headless; if it fails, open the `.gfa` in Bandage for Windows | No display in WSL. |

**What we already know** (from the first run in `archive/first_run/`): Flye found 2 circular
contigs, 3,257,901 bp (51×) and 2,326,466 bp (61×), 66.7% GC, 5.58 Mb total. Two large circular
replicons at this GC suggest a genus with a second chromosome or megaplasmid (Ralstonia-,
Cupriavidus- or Burkholderia-like). **This is a guess until MiGA answers.** Use these numbers to
sanity-check the new runs.

---

## 1. One-time setup

### 1.1 Give WSL more memory (do this first)

WSL was using only ~3 GB of the laptop's 8 GB. The file `C:\Users\Rednuerocs\.wslconfig` now
contains:

```ini
[wsl2]
memory=6GB
processors=8
swap=24GB
```

It takes effect only after WSL restarts. Close every WSL window and any app using
WSL (VS Code, terminals), then in **PowerShell**:

```powershell
wsl --shutdown
```

Reopen Ubuntu and check that it worked (expect ~5.8 GiB Mem and ~24 GiB Swap):

```bash
free -h
```

While a heavy step runs, close browsers and other large Windows apps. Windows needs the remaining
~2 GB.

### 1.2 Install the tools

Ten micromamba environments, one per tool group, so their dependencies do not clash
(`envs/*.yml`). All ten are installed. (`bio191-busco` only installed after the WSL memory
increase in 1.1; its dependency solve runs out of memory at 3 GB.) To reinstall or update:

```bash
cd ~/191/Project
bash scripts/00_setup_envs.sh            # all
bash scripts/00_setup_envs.sh busco      # just one
```

| Environment | Tools |
|---|---|
| `bio191-qc` | NanoPlot, Filtlong, FastQC, fastp, SeqKit, pigz |
| `bio191-assembly` | Flye, BWA, samtools, Polypolish, Pypolca, Bandage |
| `bio191-medaka` | Medaka |
| `bio191-spades` | SPAdes |
| `bio191-unicycler` | Unicycler (with its own SPAdes, Racon, BLAST) |
| `bio191-quast` | QUAST, NCBI Datasets CLI, skani |
| `bio191-busco` | BUSCO |
| `bio191-checkm2` | CheckM2 |
| `bio191-annot` | AMRFinderPlus, ABRicate, mlst |
| `bio191-plots` | Python, pandas, matplotlib, seaborn, Biopython, pyCirclize |

Scripts call tools through `micromamba run -n bio191-<env>`, so you never need to activate an
environment. To use a tool by hand: `micromamba activate bio191-qc`.

Record the versions once everything is installed (and again at the end):

```bash
bash scripts/record_versions.sh          # -> report/tables/tool_versions.tsv
```

### 1.3 Logging every step

Every script sources `scripts/config.sh`, which logs automatically:

| File | Contents | Use it for |
|---|---|---|
| [`PROJECT_LOG.md`](PROJECT_LOG.md) (by hand) | Decisions, setup history, problems and fixes, **progress checklist**, one entry per work session | Lab notebook; Methods + Discussion "challenges" |
| `logs/RUN_JOURNAL.md` | One section per script run: date, CPU/RAM, settings, then each step, the **exact command**, its environment, run time and exit status | Methods section, flowchart, reproducing a step |
| `logs/<script>_<date>_<time>.log` | Full console output (stdout + stderr) of that run | Debugging, quoting tool output |
| `report/tables/tool_versions.tsv` | Tool versions (from `record_versions.sh`) | Methods: software and versions |
| `report/tables/*.tsv` | Read stats, QC comparison, annotation tables | Results tables |

For the **web tools** (MiGA, Bakta web, BV-BRC) nothing is logged automatically. Fill in the
[web-tool log](#web-tool-log) at the end of this guide as you go: date, settings, job ID and tool or
database version. Take a screenshot of each submission form.

### 1.4 Running long steps safely

Several steps take hours. Run them so they survive a closed terminal:

```bash
cd ~/191/Project
nohup bash scripts/04_p3_spades.sh > /dev/null 2>&1 &
tail -f logs/04_p3_spades_*.log      # watch progress; Ctrl+C stops watching, not the job
```

**Run one heavy step at a time.** Two assemblers in parallel will run out of memory on 6 GB.

---

## Part 1: Read QC (shared by all pipelines)

*Capstone task 1. Handout: Pipeline 1 Step 1 + Pipeline 3 Step 1. Lecture M0, M2.*

```bash
bash scripts/01_read_qc.sh        # ~20-40 min
```

What it runs:

1. **NanoPlot** on the raw ONT reads → `results/01_read_qc/nanoplot_raw/NanoPlot-report.html`
2. **Filtlong** `--min_length 1000 --keep_percent 95` → `data/clean/ont_filtered.fastq.gz`
3. **NanoPlot** again on the filtered reads → `nanoplot_filtered/`
4. **FastQC** on raw Illumina → `fastqc_raw/`
5. **fastp** `--detect_adapter_for_pe --length_required 50` → `data/clean/trim_R1/R2.fastq.gz`,
   `fastp/fastp.html`
6. **FastQC** on trimmed reads → `fastqc_trimmed/`
7. **SeqKit stats** for every read file → `report/tables/read_stats.tsv`

**What to check** (numbers from the first run, for comparison):

| | Expect | Why it matters |
|---|---|---|
| ONT reads / bases | 31,620 / 325 Mb → ~21,700 / 309 Mb after Filtlong | Depth = bases ÷ 5.6 Mb ≈ 55× (M0) |
| ONT read N50 | ~20.7 kb | Longer than rRNA operons (~5 kb) and IS elements, so reads can span repeats (M4) |
| ONT quality | median Q23.6, 82% > Q20 | Justifies `--nano-hq` |
| Illumina reads | 13.91 M → 13.74 M after fastp 1.4.0 (98.8% kept; 13.76 M with fastp 1.0.1) | ~368× depth, plenty for polishing |
| Illumina Q30 | 95.2% → 95.9% | |
| GC | ~65.7% | Should match the assembly (~66.7%). A second GC peak in FastQC suggests contamination. |
| Duplication | ~11% | Normal for this depth |

**FastQC flags you will see** (all expected; see PROJECT_LOG.md, Part 1 entry): per-base content
FAIL (Tn5 bias), duplication FAIL (high depth), GC WARN (66% GC genome), per-tile FAIL, poly-G
overrepresented in raw R2 (removed by fastp).

**For the report:** a table of read statistics before and after QC, the NanoPlot
length-versus-quality plot, and the fastp summary.

---

## Part 2: Pipeline 1, long reads only (Flye → Medaka)

*Handout Pipeline 1. Lecture M3, M4, M6.*

```bash
bash scripts/02_p1_flye_medaka.sh   # Flye ~20-40 min, Medaka ~30-90 min on CPU
```

1. **Flye** `--nano-hq` on the filtered reads → `results/p1_flye/flye/assembly.fasta`,
   `assembly_graph.gfa`, `assembly_info.txt`
2. **Bandage** image → `figures/p1_flye_graph.png`
3. **Medaka** `--bacteria` (long-read polishing) → `results/p1_flye/p1_flye_medaka.fasta`

**Check:** `results/p1_flye/flye/assembly_info.txt` should list 2 contigs with `circ.` = `Y`. The
lengths should be close to 3.26 and 2.33 Mb. In Bandage, each closed replicon is one node looping
back on itself. Note each replicon's coverage. A replicon at ~1× chromosome depth is probably a
second chromosome or megaplasmid; a small one at much higher depth is a multi-copy plasmid.

Both the unpolished Flye draft and the Medaka version go into the QC comparison, so you can show
what Medaka changed.

---

## Part 3: Pipeline 2, long-read-first hybrid (Flye → Medaka → Polypolish)

*Handout Pipeline 2. Lecture M1, M6, M9. Needs Part 1 and Part 2.*

```bash
bash scripts/03_p2_polypolish.sh    # ~1-2 h (BWA on 13.8 M pairs is the slow part)
```

1. `bwa index` on the Medaka assembly.
2. `bwa mem -a` aligns R1 and R2 **separately**. `-a` keeps every equally good hit, so reads in
   repeats are not forced onto one copy.
3. `polypolish filter` (removes pairs with unlikely insert sizes), then `polypolish polish` →
   `results/p2_polypolish/p2_flye_polypolish.fasta`.
4. Optional: set `RUN_PYPOLCA=1` in `config.sh` to add `pypolca run --careful` (handout "going
   further").
5. The four SAM files (~12 GB) are deleted at the end; re-run the script to recreate them.

**No Bandage step here:** polishing corrects bases but never changes the assembly graph, so Pipeline 2 has the same structure as Pipeline 1 and shares its Flye graph image (`figures/p1_flye_graph.png`). The handout also uses Bandage only for Flye and SPAdes.

**Check:** the contig count and lengths should be unchanged (±1–2 bp). Polishing fixes bases; it
can never join contigs. In Part 6, compare the indels per 100 kbp and the BUSCO/CheckM2 scores of
Flye draft → Medaka → Polypolish.

---

## Part 4: Pipeline 3, short reads only (SPAdes)

*Handout Pipeline 3. This is the capstone's literal "assemble using short-read data" step.
Lecture M3, M4, M5.*

```bash
nohup bash scripts/04_p3_spades.sh > /dev/null 2>&1 &   # several hours at full depth
```

- `spades.py --isolate -1 trim_R1 -2 trim_R2 -t 6 --memory 5`
- Output: `results/p3_spades/spades/contigs.fasta`, `scaffolds.fasta`,
  `assembly_graph_with_scaffolds.gfa`. Contigs of at least 1 kb are copied to
  `results/p3_spades/p3_spades.fasta`, the file used for QC.
- If it stops with "Killed", exit 137 or a memory error: lower `THREADS` to 4 in
  `config.sh`, close Windows apps, and run the script again. It resumes with `spades.py --continue`.

**Expect:** tens of contigs. Every repeat longer than the read pairs can bridge (rRNA operons,
insertion sequences) ends a contig. Headers look like `>NODE_1_length_801302_cov_17.4`:
contig number, length and k-mer depth.

---

## Part 5: Pipeline 4, short-read-first hybrid (Unicycler)

*Handout Pipeline 4. Lecture M3, M4, M9.*

```bash
nohup bash scripts/05_p4_unicycler.sh > /dev/null 2>&1 &   # several hours
```

- `unicycler -1 trim_R1 -2 trim_R2 -l ont_filtered --spades_options "--memory 5"`
- Output: `results/p4_unicycler/p4_unicycler.fasta`. Headers look like
  `>1 length=… depth=1.00x circular=true`. `circular=true` marks a closed replicon. Each
  replicon's depth relative to the chromosome estimates its copy number.
- If memory fails: same advice as SPAdes (lower `THREADS`, re-run).

---

## Part 6: Compare the assemblies and pick the final genome

*Capstone task 2 "Evaluate the assembly quality". Handout QC steps + comparison table. Lecture M8.*

```bash
bash scripts/06_assembly_qc.sh
```

It runs on whatever assemblies exist, so you can run it after each pipeline:

- **QUAST**: all assemblies in one report → `results/qc_compare/quast/report.html`
- **BUSCO**: `--auto-lineage-prok` until you set `BUSCO_LINEAGE` → `results/qc_compare/busco/`
- **CheckM2**: completeness + contamination → `results/qc_compare/checkm2/quality_report.tsv`
  (downloads ~3 GB of database the first time)
- **skani** ANI to the reference (only after Part 7)
- **Comparison** → `report/tables/assembly_comparison.tsv` and the heatmap
  **`figures/assembly_qc_heatmap.png`**. Rows are metrics and columns are pipelines. Colour runs
  from best (green) to worst (red) within each row; grey means neutral or tied. The real value is
  printed in each cell.

### How to choose the final assembly

Never use N50 alone (M8). Score the three axes:

1. **Contiguity:** fewest contigs; every replicon closed (Flye `circ.=Y`, Unicycler
   `circular=true`).
2. **Completeness:** highest BUSCO complete and CheckM2 completeness, lowest BUSCO
   fragmented/missing. Frameshift indels show up as fragmented BUSCOs.
3. **Correctness:** CheckM2 contamination < 5%. After Part 7, look at misassemblies, indels and
   mismatches per 100 kbp against the reference, and use them only to *compare* pipelines.

Expected winner: **P2 (Flye + Medaka + Polypolish)** or **P4 (Unicycler)**, with P2 most likely
given 55× of Q21 long reads. If they tie, prefer the one with all replicons circular and the lower
indel rate. Then set in `scripts/config.sh`:

```bash
FINAL_PIPELINE="p2_flye_polypolish"   # or p1_flye_medaka / p3_spades / p4_unicycler
```

and run:

```bash
bash scripts/08_prepare_final.sh      # -> results/final/VH59KT_2_final.fasta
```

Contigs are renamed `VH59KT_2_contig_1`, `_2`, … so all web tools show the same names.
**Write 3–5 sentences justifying your choice** while the numbers are fresh; this goes straight into
the Discussion.

---

## Part 7: Identify the organism with MiGA TypeMat

*Capstone "Genome Annotation": identify the genus and species with MiGA, TypeMat module.*

1. Go to **https://uibk.microbial-genomes.org/** and create an account / log in.
2. Choose the **TypeMat** database (prokaryotic genomes from type material) and its option to
   classify (query) your own genome.
3. Upload `results/final/VH59KT_2_final.fasta`. Give it a clear name (e.g. `VH59KT_2_Bud11`) and
   mark it as a genome from an isolate (not a metagenome-assembled genome).
4. Wait for the job (minutes to a few hours). Download or screenshot:
   - the **closest relative** (type strain) and its **ANI** and **AAI**;
   - the **taxonomic classification** with p-values at each rank (genus, species);
   - the **novelty** report (whether it may be a new species);
   - MiGA's own quality estimate (completeness/contamination); compare it with CheckM2.
5. Save everything into `results/annotation/miga/` and fill in the [web-tool log](#web-tool-log).

**Interpreting the result:** ANI ≥ 95–96% to a type strain → same species. Below that, but with
AAI and the genus p-value supporting the genus, → a possible novel species of that genus. Report
the p-values; do not over-claim.

### 7b. Re-run QC against the closest type strain

Find the NCBI assembly accession (`GCF_…` or `GCA_…`) of MiGA's closest type strain. MiGA
usually links it; otherwise search the strain on NCBI Datasets. Then in `scripts/config.sh` set:

```bash
REF_ACCESSION="GCF_xxxxxxxxx.x"
BUSCO_LINEAGE="xxxxx_odb10"      # the order/family set for the genus (`busco --list-datasets`),
                                 # or the specific lineage auto-lineage picked
AMR_ORGANISM=""                  # only if listed by: micromamba run -n bio191-annot amrfinder -l
```

and run:

```bash
bash scripts/07_get_reference.sh    # -> databases/reference/ref.fna
bash scripts/06_assembly_qc.sh      # QUAST now adds misassemblies, indels, mismatches, genome fraction
```

Check that the final pick from Part 6 still holds.

> **Trap:** the handout's reference came from the same sample, so agreement meant near-perfect
> accuracy. Ours is a **different strain** of the species. Real biological differences show up as
> "mismatches", "indels" and even "misassemblies". Compare pipelines with each other; do not quote
> these as error rates.

---

## Part 8: Annotation (Bakta web and RASTk)

*Capstone "Genome Annotation": genes, CDS, tRNA, rRNA, ncRNA; functional annotation; GFF3 / GenBank.*

### 8a. Bakta (web, full database)

1. Open **https://bakta.computational.bio/**.
2. Upload `results/final/VH59KT_2_final.fasta`.
3. Settings:
   - **Genus / Species / Strain**: from MiGA (strain `Bud11`). Leave the species blank if MiGA
     suggests a novel species.
   - **Complete genome**: tick **only if every contig is circular** (Flye `circ.=Y` /
     Unicycler `circular=true`). Never for the SPAdes draft.
   - **Translation table 11**; **locus tag prefix** e.g. `VH59KT2`.
   - Keep the defaults for everything else.
4. When the job finishes, download **all** result files into `results/annotation/bakta_web/`:
   `.gff3`, `.gbff`, `.tsv`, `.faa`, `.ffn`, `.fna`, `.json`, `.txt` (summary) and the circular
   plot (`.png`/`.svg`).
5. Write the Bakta version and database version (shown on the result page or in the `.txt`) in
   the [web-tool log](#web-tool-log).

Bakta renames contigs and features. Always use its `.fna`, `.faa` and `.gff3` together.

### 8b. RASTk (BV-BRC)

1. Log in at **https://www.bv-brc.org/** (free account).
2. **Services → Genomics → Genome Annotation**.
3. Contigs: upload `results/final/VH59KT_2_final.fasta` to your workspace. Domain **Bacteria**,
   taxonomy name from MiGA, genetic code **11**, annotation recipe **default (RASTtk)**, output
   name `VH59KT_2_Bud11_RASTk`.
4. When the job finishes, download into `results/annotation/rastk/`: the **GFF**, **GenBank**,
   **feature table (.txt/.tsv)**, protein FASTA, **subsystems** table and the genome report
   (PDF/HTML). The BV-BRC report also lists AMR genes and "specialty genes" (virulence, drug
   targets), a useful cross-check for Part 9.
5. Log it in the [web-tool log](#web-tool-log).

### 8c. Functional annotation (optional in the instructions)

Bakta web uses the **full database**, so its `.tsv` already carries COG IDs and categories, EC
numbers, GO terms and (where available) KEGG IDs for many CDS. `scripts/summarize_annotation.py`
turns these into the functional table (Part 10). RASTk adds **subsystems** (SEED functional roles),
another functional layer to compare.

If you need full KEGG pathways or more COG coverage, upload Bakta's `.faa` to
**eggNOG-mapper web** (http://eggnog-mapper.embl.de/) and save the `.emapper.annotations` file in
`results/annotation/eggnog/`. This step is optional.

---

## Part 9: Resistance, virulence and typing

*Handout Step 5. Not required by the capstone; adds biological insight (bonus).*

```bash
bash scripts/09_gene_searches.sh
```

Uses the Bakta web files:

- **AMRFinderPlus** `--plus` → `results/annotation/gene_searches/amrfinder.tsv`
- **ABRicate** VFDB (virulence) → `vfdb.tsv`; CARD (resistance cross-check) → `card.tsv`
- **mlst** → `mlst.tsv`. A `-` means there is no MLST scheme for this species, which is normal
  for many environmental genera.

For each hit, note **which replicon** it sits on (chromosome vs second replicon). A closed
assembly lets you say this with confidence (handout Pipeline 1 "Try this").

---

## Part 10: Tables and figures

*Capstone "Data Interpretation and Visualization".*

```bash
bash scripts/10_annotation_summary.sh
```

| Output | Content | Capstone deliverable |
|---|---|---|
| `report/tables/feature_summary.tsv` | CDS, tRNA, rRNA, tmRNA, ncRNA, CRISPR, … per replicon (Bakta) | Summary of identified features |
| `report/tables/rast_feature_summary.tsv` | Same counts from RASTk | Tool comparison |
| `report/tables/functional_annotation.tsv` | Every CDS: locus tag, gene, product, EC, GO, COG, KEGG | Table of functionally annotated genes |
| `report/tables/functional_annotation_stats.tsv` | % of CDS with a name / EC / GO / COG; % hypothetical | Results text |
| `report/tables/cog_category_counts.tsv` | CDS per COG category | Genome content |
| `figures/genome_map.png` | Circular map per replicon: CDS by strand, rRNA/tRNA, GC content, GC skew | Genome map |
| `figures/assembly_qc_heatmap.png` | QC heatmap of the four pipelines (Part 6) | Heatmap |
| `figures/p*_graph.png` | Bandage assembly graphs | Assembly structure |
| Bakta web circular plot | Bakta's own map (in `bakta_web/`) | Alternative genome map |

Optional, if you want a nicer interactive map: upload the Bakta `.gbff` to **Proksee**
(https://proksee.ca) and export a PNG.

**Interpretation prompts** for the Results/Discussion:
- Replicon sizes, GC, copy number (coverage ratio): is the second replicon a chromosome
  (rRNA operons or essential genes present) or a megaplasmid?
- Where do rRNA operons sit? Did they break the SPAdes assembly (P3 vs P2 contig counts)?
- GC skew: does it switch sign at one origin/terminus per replicon?
- Coding density, number of CDS, % hypothetical: typical for the genus?
- COG profile: what functions dominate (metabolism, transport, signal transduction)? What does
  that say about the organism's lifestyle and environment?
- AMR, virulence and secondary-metabolite genes → potential applications (bonus).

---

## Part 11: Writing the report

Required structure (PDF with citations): **Abstract, Introduction, Methods, Results, Discussion,
Conclusion**.

| Section | Pull from |
|---|---|
| Methods: data | `report/tables/read_stats.tsv`, read headers (R10.4.1, Dorado SUP v4.3.0; Illumina 2 × 151) |
| Methods: workflow + flowchart | The workflow diagram above, `logs/RUN_JOURNAL.md` (exact commands), `report/tables/tool_versions.tsv`, the web-tool log |
| Methods: deviations | Section 0 of this guide (no subsampling, `--nano-hq`, Medaka, reference choice) |
| Results: QC | NanoPlot, fastp, FastQC plots |
| Results: assembly | `figures/assembly_qc_heatmap.png`, `assembly_comparison.tsv`, Bandage images |
| Results: taxonomy | MiGA result (closest type strain, ANI/AAI, p-values) |
| Results: annotation | `feature_summary.tsv`, functional stats, COG table, `genome_map.png`, AMR/VF/MLST |
| Discussion | Pipeline trade-offs (M9), limits of a type-strain reference, applications |

Before writing, run `bash scripts/record_versions.sh` once more so the versions match what you ran.

### Citations to include (beyond the handout's list)

Medaka (ONT, GitHub); FastQC (Andrews 2010); SeqKit (Shen et al. 2016); CheckM2 (Chklovski et
al. 2023, *Nat Methods*); skani (Shaw & Yu 2023, *Nat Methods*); MiGA (Rodriguez-R et al. 2018,
*Nucleic Acids Res*); RASTtk (Brettin et al. 2015, *Sci Rep*); BV-BRC (Olson et al. 2023,
*Nucleic Acids Res*); CARD (Alcock et al. 2023); pyCirclize (GitHub); Filtlong (GitHub);
Pypolca (Bouras et al. 2024), if used.

---

## Optional extras (not required)

Follow-ups added on 2026-12-02 after Pipeline 1 split the 3.26 Mb replicon at a 118.6 kb element.
They live in `scripts/extras/` and write to `results/extras/`; the core workflow does not need them.

| Script | What it does | Status |
|---|---|---|
| `scripts/extras/element_structure_check.sh` | Counts long reads supporting element integrated / deleted / free circle | Done (`report/tables/extras/element_junction_reads.tsv`) |
| `scripts/extras/p1b_flye_raw.sh` | Pipeline 1 with Flye `--nano-raw` | Done (also split) |
| `scripts/extras/p1c_integrated_medaka.sh` | Medaka on the first run's integrated, closed chromosome | Done |
| `scripts/extras/p2c_polypolish.sh` | Polypolish on P1c (closed-chromosome hybrid) | Not run (~2.5 h) |
| `scripts/extras/same_strain/ss_compare.sh` | QUAST, skani and contig placement of all four assemblies against the **published genome of this same strain** (Bu-D11, GCA_058934665.1) | Done 2026-12-04 (`report/tables/extras/same_strain_*.tsv`) |

To include them in the QC comparison: `INCLUDE_EXTRAS=1 bash scripts/06_assembly_qc.sh`.
See PROJECT_LOG.md (2026-12-02 entries) for the findings.

### Extension: comparison with the published genome of the same strain

**Why:** QUAST's correctness numbers against the type strain (NCPPB 325, ANI 96.17%) mostly measure
differences between two strains, so they cannot rank the pipelines on accuracy. The isolate's own
genome is public: *R. solanacearum* Bu-D11, GCA_058934665.1, NCBI "Complete Genome" (chromosome
3,257,901 bp + megaplasmid pMega 2,326,465 bp; Autocycler 0.4.0; same BioSample SAMN61028615).

```bash
bash scripts/extras/same_strain/ss_compare.sh     # ~5 min: download, QUAST, skani, minimap2 placement
```

**Read the result with one caveat:** the published genome was assembled from the same isolate's
reads, with a different method (Autocycler consensus). Agreement with it means two independent
assembly methods reached the same sequence, which is strong evidence, but it is not an
independent truth set.

### Extension: protein structure prediction (AlphaFold)

**Question:** what might the proteins Bakta could not name be doing? Bakta left 277 CDS as
"hypothetical protein". Structure is conserved longer than sequence, so a predicted 3D model can
match a known protein when BLAST-style searches fail. Results are **putative functions**, to be
reported as hypotheses.

**Why not on this PC:** AlphaFold needs an NVIDIA GPU (the RX 6600 cannot be used from WSL) and
more RAM. Predictions run on Google Colab's free GPU with **ColabFold** (AlphaFold2 + fast MMseqs2
MSAs). Everything before and after runs locally in the `bio191-structure` env (`envs/structure.yml`:
Foldseek, Biopython, pandas, matplotlib).

**Targets** (`scripts/extras/alphafold/af_select_targets.py`, 45 proteins, 14,206 residues):

| Tier | Rule | Count |
|---|---|---|
| A | every protein on the 118.6 kb mobile element (contig_3) that is hypothetical, DUF-family, the type III effector, or secreted / signal-peptide | 20 |
| B | the 25 longest hypothetical proteins elsewhere (100–1,000 aa; shorter ORFs rarely fold confidently, longer ones may not fit a free Colab GPU) | 25 |

**Step 1: prepare (local, ~1 min)**

```bash
bash scripts/extras/alphafold/af_prepare.sh          # targets + AlphaFold DB look-up
bash scripts/extras/alphafold/af_foldseek_dbs.sh     # one-off: Foldseek PDB + AFDB/Swiss-Prot databases
```

`af_prepare.sh` also checks the **AlphaFold Protein Structure Database**: when Bakta linked a
protein to a UniProt entry (UniRef100 = identical, UniRef90 = ≥90% identical), the existing model
is downloaded to `results/structure/afdb_models/` and its real identity to our protein is
reported in `results/structure/afdb_lookup.tsv`. On 2026-12-03 this found 24 of the 45 targets
(all ≥90% homologs, none identical). These are a first look only; our own predictions are the result.

**Step 2: ColabFold on Google Colab (web, ~2–4 h of GPU time)**

1. Copy `results/structure/colabfold_input/` (45 small `.fasta` files, one per protein) to a
   Google Drive folder, e.g. `MyDrive/bio191_colabfold/input/`.
   (Done 2026-12-03: all 45 files are in `MyDrive/bio191_colabfold/input/` of the UP account.)
2. Open the ColabFold **batch** notebook:
   <https://colab.research.google.com/github/sokrypton/ColabFold/blob/main/batch/AlphaFold2_batch.ipynb>
3. **Runtime → Change runtime type → T4 GPU.**
4. Settings: `input_dir = /content/drive/MyDrive/bio191_colabfold/input`,
   `result_dir = /content/drive/MyDrive/bio191_colabfold/output`, `msa_mode = MMseqs2 (UniRef+Environmental)`,
   `num_models = 5`, `num_recycles = 3`, `num_relax = 0`, `use_templates = False`,
   `do_not_overwrite_results = True` (all defaults). Results go straight to Drive, so a
   disconnected session loses nothing: re-run and it skips finished proteins.
5. **Runtime → Run all**, allow Drive access. A 100–500 aa protein takes ~2–6 min with 5 models.
   If the free GPU quota runs out, continue the next day, or split the inputs into 2–3 folders.
   (Faster but weaker: `num_models = 1`. Say which you used in Methods.)
6. Download the `output` folder (zip is fine) and unzip it into
   `results/structure/colabfold_output/` on this PC (Drive/OneDrive, same as the RASTk files).
7. Record the ColabFold version printed at the top of the notebook, the date and the settings in the
   [Web-tool log](#web-tool-log).

Optional, for 2–3 key proteins: **AlphaFold Server** (AlphaFold 3, <https://alphafoldserver.com>,
20 jobs/day, Google sign-in) by pasting the sequence from `results/structure/targets.faa`.

**Step 3: analyse (local, ~10 min)**

```bash
bash scripts/extras/alphafold/af_analyze.sh
```

1. Takes the rank-1 model of each protein (ColabFold, or the AFDB homolog if no ColabFold model yet:
   marked `*` in the figure) into `results/structure/models/`.
2. Mean **pLDDT** per model (AlphaFold's per-residue confidence: ≥90 very high, 70–90 confident,
   50–70 low, <50 very low / likely disordered) and pTM.
3. **Foldseek** structural search of every model against the PDB (solved structures) and
   AFDB/Swiss-Prot (models of reviewed proteins with curated functions).
4. Evidence per protein: **supported** (pLDDT ≥70, hit probability ≥0.9, TM-score ≥0.5),
   **tentative** (pLDDT ≥50, probability ≥0.5, TM ≥0.3: a shared domain) or **no match**.
   The best hit is the one covering most of our protein (highest query TM-score among hits with
   probability ≥0.5), because Foldseek probability reaches 1.0 even for one small shared domain.
5. Writes `report/tables/structure/structure_predictions.tsv` and `figures/structure_plddt.png`.

**Step 4: interpret (by hand).** For each supported or tentative hit, read the hit's description
(PDB entry or UniProt page), fill the `putative_function` column, and check that it fits the
neighbouring genes (e.g. a heavy-metal-resistance neighbourhood on the element). Optional: view a
model in Mol* (<https://molstar.org/viewer>, open `results/structure/models/<locus>.pdb`, colour by
B-factor = pLDDT) for a report figure.

**Report wording:** "Structures were predicted with ColabFold v… (AlphaFold2, MMseqs2 MSAs, 5
models, 3 recycles) and compared with the PDB and AlphaFold DB/Swiss-Prot using Foldseek v…;
functions inferred from structural similarity are putative."

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Killed`, exit 137, `std::bad_alloc`, SPAdes "not enough memory" | Check `free -h` shows ~6 GB + 24 GB swap (Section 1.1). Lower `THREADS` to 4 in `config.sh`. Close Windows apps. Re-run (SPAdes resumes). |
| Whole WSL freezes | Too much swapping. Use `THREADS=4`, or `MEM_GB=4`, and run only one heavy step at a time. |
| `Bandage image failed` | Install Bandage for Windows and open `results/.../*.gfa` from `\\wsl$\Ubuntu\home\rednuerocs\191\Project`. Export the image manually. |
| Medaka model error | Run `medaka tools list_models`. Replace `--bacteria` with `-m r1041_e82_400bps_sup_v4.3.0` in `02_p1_flye_medaka.sh`. |
| BUSCO auto-lineage fails or is slow | Set `BUSCO_LINEAGE` (e.g. `bacteria_odb10` as a generic fallback) and re-run `06`. |
| CheckM2 download fails | `micromamba run -n bio191-checkm2 checkm2 database --download --path databases/checkm2`, then re-run. |
| `micromamba: env not found` | `bash scripts/00_setup_envs.sh <name>` |
| Need to redo a pipeline from scratch | Delete its `results/p*/` folder and re-run its script. The raw reads are never modified. |

**Rough timeline on this laptop:** setup 1 h · read QC 0.5 h · P1 1–2 h · P2 1–2 h · P3 3–8 h ·
P4 4–10 h · QC 1–2 h · web jobs 0.5–1 day of waiting · summaries 0.5 h. Start P3/P4 overnight.

---

## Deliverables checklist

- [ ] Read QC reports and read statistics table (task 1)
- [ ] Four assemblies + QC comparison table and heatmap (task 2)
- [ ] Final assembly choice, justified
- [ ] MiGA TypeMat taxonomy (genus/species, ANI/AAI, p-values)
- [ ] **Annotated genome file, GFF3 and GenBank** (Bakta web; RASTk as a second annotation)
- [ ] **Summary of identified features** (`feature_summary.tsv`)
- [ ] **Table of functionally annotated genes** (`functional_annotation.tsv`)
- [ ] **Figures**: genome map, heatmap, assembly graphs
- [ ] Insights into genome structure and content
- [ ] Report PDF: Abstract, Introduction, Methods (with flowchart), Results, Discussion,
      Conclusion, citations
- [ ] Bonus: AMR / virulence / typing and biological applications
- [ ] FAIR: raw-read accessions or source noted, versions recorded, all steps documented (`logs/`)

---

## Web-tool log

Fill in as you go; it is the only record of the web steps.

| Date | Tool | Input file | Settings | Job ID / link | Tool + DB version | Output saved to |
|---|---|---|---|---|---|---|
| 2026-12-02 | MiGA (TypeMat) | `results/final/VH59KT_2_final.fasta` | site down; to retry | | | `results/annotation/miga/` |
| 2026-12-02 | PubMLST species ID (rMLST), MiGA substitute | `results/final/VH59KT_2_final.fasta` | default | | | Result: *Ralstonia solanacearum* (confirmed by ANI 96.17% to type strain NCPPB 325, `report/tables/species_ani_type_strains.tsv`) |
| 2026-12-02 (15:13–15:23 UTC) | Bakta web | `results/final/VH59KT_2_final.fasta` | genus=Ralstonia, species=solanacearum, complete=no, translation table 11 | job c9c7a50d-e228-4049-a398-7b787bdde06b | Bakta 1.12.2, DB v6.0 (full) | `results/annotation/bakta_web/` |
| | BV-BRC RASTk | `results/final/VH59KT_2_final.fasta` | recipe=default, code 11, taxon= | | | `results/annotation/rastk/` |
| 2026-12-03 | AlphaFold DB API (extension) | 24 UniProt accessions from Bakta UniRef90 links | automatic (`af_prepare.sh`) | | AFDB current release | `results/structure/afdb_lookup.tsv` |
| | ColabFold batch notebook (extension) | `results/structure/colabfold_input/` (45 proteins) | MMseqs2 (UniRef+Environmental), 5 models, 3 recycles, no relax, no templates, T4 GPU | | ColabFold v… | `results/structure/colabfold_output/` |
| | eggNOG-mapper (optional) | Bakta `.faa` | | | | `results/annotation/eggnog/` |
