# Project log: BIO191 Capstone, VH59KT_2 (Bud11)

A lab-notebook record of the project: what was done, when, with which command, what came out,
and what went wrong. It complements the automatic logs:

| Record | What it covers | Written by |
|---|---|---|
| **`PROJECT_LOG.md`** (this file) | Decisions, manual and web steps, problems and fixes, progress checklist | You, by hand, after each work session |
| `logs/RUN_JOURNAL.md` | Every script run: each step, exact command, environment, duration, exit status | Automatic (`scripts/config.sh`) |
| `logs/<script>_<date>_<time>.log` | Full console output of each script run (not in git) | Automatic |
| `report/tables/tool_versions.tsv` | Versions of all installed tools | `scripts/record_versions.sh` |
| `GUIDE.md` → *Web-tool log* | MiGA, Bakta web, BV-BRC jobs: settings, job IDs, versions | You, by hand |

**How to keep it:** after each session, tick the checklist in Section 4 and add an entry in
Section 5 using the [template](#entry-template). Write down anything surprising: odd numbers,
errors, re-runs, changed settings. These notes become the report's Methods and Discussion
("challenges").

---

## 1. Data

| Item | Value |
|---|---|
| Sample | `VH59KT_2_sample_2_Bud11` |
| Source | Provided by FIC; files dated 2026-09-06 in `ont and illumina reads (from FIC)/` |
| Nanopore | `VH59KT_2_sample_2_Bud11_nanopore.fastq.gz`, 31,620 reads, 325.4 Mb, R10.4.1 flow cell `PBG46187`, Dorado basecaller model `dna_r10.4.1_e8.2_400bps_sup@v4.3.0`, barcode17, run started 2025-10-13 |
| Illumina | `…_illumina_R1/R2.fastq.gz`, 13,909,890 reads (6.95 M pairs), 2 × 151 bp, instrument `LH00941` (flow cell `23F5NJLT3`) |
| Expected genome | ~5.6 Mb, ~66.7% GC, 2 circular replicons (from the first run) |
| Read depth | ONT ~58×, Illumina ~370× (no subsampling) |

---

## 2. Decisions

| Date | Decision | Reason |
|---|---|---|
| 2026-12-02 | Run all **four** handout pipelines (P1 Flye, P2 Flye + Polypolish, P3 SPAdes, P4 Unicycler) | Instructor's pipeline page; compare strategies |
| 2026-12-02 | **Skip subsampling**; use full read sets | Instructed |
| 2026-12-02 | `flye --nano-hq` instead of `--nano-raw` | Reads are R10.4.1 SUP v4.3.0 (~Q21); handout recommends `--nano-hq` for such data |
| 2026-12-02 | Add **Medaka** (`--bacteria`) to P1; P2 polishes the Medaka output | Basecaller model known from read headers; Wick et al. 2023 order |
| 2026-12-02 | Choose the final genome **by QC** (QUAST, BUSCO, CheckM2), not in advance | Justify the choice with data |
| 2026-12-02 | No reference at first; after **MiGA TypeMat** identifies the species, download the closest type strain and re-run QUAST | Organism unknown |
| 2026-12-02 | Annotation on the web: **Bakta web** (full DB), **RASTk on BV-BRC**, **MiGA TypeMat**; AMRFinderPlus / ABRicate / mlst locally | Avoid large local databases; capstone-required tools |
| 2026-12-02 | Main figure: **pipeline QC comparison heatmap**; also a circular genome map | User choice; genome map required by instructions |
| 2026-12-02 | WSL limited to **6 GB RAM + 24 GB swap**, `THREADS=6`, `MEM_GB=5` | Laptop has 8 GB RAM |
| 2026-12-02 | Guide and setup kept as repo files, committed locally; **not pushed** yet | User choice |

---

## 3. Work done

### Before 2026-12-02: first run (another machine, `/home/lenovo/capstone-project/pipeline-2`)

Times are from that machine's tool logs.

| When | Step | Command / tool | Result |
|---|---|---|---|
| 2026-11-20 00:33 | ONT QC | NanoPlot 1.48.0 | 31,620 reads, N50 20.7 kb, median Q23.6 |
| (not logged) | ONT filtering | Not recorded; most likely `filtlong --min_length 1000 --keep_percent 95` (re-running that on 2026-12-02 gave exactly the same 21,668 reads / 309,126,841 bp) | 21,668 reads, 309 Mb (95%), min 2,390 bp |
| (not logged) | Illumina trimming | fastp 1.0.1 `--detect_adapter_for_pe --length_required 50` | 13.76 M reads kept (98.9%) |
| 2026-11-20 01:12–01:32 | Assembly | `flye --nano-raw … --threads 8` (Flye 2.9.6) | 2 circular contigs: 3,257,901 bp (51×) + 2,326,466 bp (61×) |
| 2026-11-22 | Polishing | `bwa mem -a` (0.7.19) per mate → Polypolish filter + polish | `VH59KT_2_polished.fasta`, 5,584,367 bp, 66.66% GC |
| 2026-11-24 | GitHub | Repo `alexgaaranes/BIO191-Capstone`: initial commit + README | Small result files only; reads and SAMs git-ignored |

### 2026-12-02: reset and setup for the four-pipeline workflow (this laptop, WSL Ubuntu 22.04)

| Time | Step | What was done | Result / notes |
|---|---|---|---|
| ~05:20 | Review | Inspected folder: reads, fastp/NanoPlot reports, Flye output, 4 SAM files (~12 GB) | Reconstructed the first-run pipeline (above) |
| 05:27 | Adopt GitHub repo | `git remote add origin https://github.com/alexgaaranes/BIO191-Capstone.git`; `git fetch origin`; `git reset origin/main`; `git branch --set-upstream-to=origin/main main`; `git checkout -- .gitignore README.md` | Local `main` = `origin/main`; tracked files were byte-identical to local copies |
| ~05:30 | Clean-up | Deleted git-ignored intermediates **except the original reads**: 4 SAM files, trimmed/filtered/duplicate FASTQs, BWA index, Flye stage folders and log, per-plot NanoPlot HTML and log | Folder 14 GB → 1.3 GB. `git clean -X` was **not** used because it would also delete the raw-read folder |
| 05:39 | WSL memory | Created `C:\Users\Rednuerocs\.wslconfig`: `memory=6GB`, `processors=8`, `swap=24GB` | Takes effect only after a full `wsl --shutdown` |
| 05:39 | Folder layout | `git mv` first-run outputs → `archive/first_run/`; created `data/raw` (symlinks `ont.fastq.gz`, `illumina_R1/R2.fastq.gz`), `envs/`, `scripts/`, `results/`, `databases/`, `figures/`, `report/tables/`, `logs/` | Raw reads untouched |
| 05:40–05:55 | Environments | `bash scripts/00_setup_envs.sh` (micromamba, one env per tool group) | 9 of 10 installed. **BUSCO failed**: dependency solve killed (out of memory at the 3 GB limit) |
| ~05:45 | Scripts + guide | Wrote `scripts/config.sh`, `01`–`10`, `compare_assemblies.py`, `summarize_annotation.py`, `genome_map.py`, `record_versions.sh`, `GUIDE.md` | Step logging to `logs/RUN_JOURNAL.md` built into `config.sh` (requested) |
| ~05:46 | Test logging | Throw-away test script in the scratch area | Commands, durations and non-zero exits recorded correctly |
| ~05:50 | BUSCO retry | Pinned `busco=5.8.3` in `envs/busco.yml`, re-ran installer | Killed again (out of memory); deferred until WSL restart |
| ~05:55 | Test figures | Ran heatmap, genome map and annotation summary on **mock** data | Fixed: pyCirclize `fill_between` argument; GO-term prefix in the functional table |
| 05:57 | Smoke tests | `Bandage image` headless on the archived graph; `quast.py --version` | Bandage OK. **QUAST 5.3.0 crashed**: `No module named 'distutils'` (Python 3.13) |
| 05:58 | QUAST fix | `micromamba install -n bio191-quast setuptools`; added `setuptools` to `envs/quast.yml` | QUAST v5.3.0 runs; test on the archived assembly OK |
| 06:0x | WSL restart (attempts 1–2) | Restart from Windows | Did **not** take effect: VM uptime unchanged (still 3.8 GiB, 1 GB swap) |
| 06:20 | WSL restart (attempt 3) | `wsl.exe --shutdown` run from inside the session | Worked: **5.8 GiB RAM, 24 GiB swap, 8 CPUs** |
| 06:26 | BUSCO | `bash scripts/00_setup_envs.sh busco` | BUSCO 5.8.3 installed; all 10 environments working |
| 06:26 | Versions | `bash scripts/record_versions.sh` | `report/tables/tool_versions.tsv` |
| 06:27 | Commit | Repo-local identity `alexgaaranes <aaaranes@up.edu.ph>`; commit `84619cf` | One commit ahead of `origin/main`; not pushed |

**Installed versions** (`report/tables/tool_versions.tsv`): NanoPlot 1.48.0, Filtlong 0.3.1,
FastQC 0.13.0, fastp 1.4.0, SeqKit 2.14.0, Flye 2.9.7, BWA 0.7.19, samtools 1.24,
Polypolish 0.7.1, Pypolca 0.5.0, Bandage 0.9.0, Medaka 2.3.0, SPAdes 4.3.0, Unicycler 0.5.1,
QUAST 5.3.0, skani 0.4.0, NCBI Datasets 18.42.0, BUSCO 5.8.3, CheckM2 1.1.0,
AMRFinderPlus 3.12.8, ABRicate 1.4.0, mlst 2.35.0, pyCirclize 1.10.1.

Note for the report: fastp (1.4.0 vs 1.0.1) and Flye (2.9.7 vs 2.9.6) are newer than in the
first run.

---

## 4. Steps to do (checklist)

Tick each box and fill in the date and a short note. GUIDE.md has the details for each part.
Script steps log themselves to `logs/RUN_JOURNAL.md`; web steps (🌐) must be logged by hand in
GUIDE.md's *Web-tool log*.

| ✓ | Part | Step | Command / where | Est. time | Date done | Notes (key numbers, problems) |
|---|---|---|---|---|---|---|
| [x] | Setup | Environments, WSL memory, guide | Section 3 above | — | 2026-12-02 | All 10 envs OK |
| [x] | Setup | Push setup to GitHub (optional) | `git push origin main` | 1 min | 2026-12-02 | 25 commits pushed (69dd1a9..a0d12b7) |
| [x] | 1 | Read QC, filtering, trimming | `bash scripts/01_read_qc.sh` | 0.5 h | 2026-12-02 | ONT 21,668 reads / 309.1 Mb (~55×); Illumina 13.74 M reads / 2.06 Gb (~368×), Q30 95.9% |
| [ ] | 2 | P1: Flye `--nano-hq` + Medaka | `bash scripts/02_p1_flye_medaka.sh` | 1–2 h | | contigs, circular?, coverage |
| [ ] | 3 | P2: BWA + Polypolish | `bash scripts/03_p2_polypolish.sh` | 1–2 h | | lengths unchanged? |
| [x] | 4 | P3: SPAdes (overnight) | `nohup bash scripts/04_p3_spades.sh > /dev/null 2>&1 &` | 3–8 h | | contigs, N50, any OOM/resume |
| [x] | 5 | P4: Unicycler (overnight, after P3) | `nohup bash scripts/05_p4_unicycler.sh > /dev/null 2>&1 &` | 4–10 h | | circular=true count |
| [x] | 6 | QC comparison (no reference) | `bash scripts/06_assembly_qc.sh` | 1–2 h | | BUSCO lineage picked, heatmap |
| [x] | 6 | Choose final assembly | Set `FINAL_PIPELINE` in `scripts/config.sh`; write the justification here | — | | which and why |
| [x] | 6 | Prepare upload file | `bash scripts/08_prepare_final.sh` | 1 min | | |
| [ ] | 7 🌐 | MiGA TypeMat classification | https://uibk.microbial-genomes.org/ → `results/annotation/miga/` | hours (queue) | | closest type strain, ANI/AAI, p-values |
| [x] | 7 | Reference + QC with reference | Set `REF_ACCESSION`, `BUSCO_LINEAGE` → `bash scripts/07_get_reference.sh` → `bash scripts/06_assembly_qc.sh` | 1–2 h | | final choice still holds? |
| [x] | 8 🌐 | Bakta web annotation | https://bakta.computational.bio/ → `results/annotation/bakta_web/` | 0.5–2 h | | Bakta + DB version, complete=? |
| [ ] | 8 🌐 | RASTk on BV-BRC | https://www.bv-brc.org/ → `results/annotation/rastk/` | hours (queue) | | job ID |
| [ ] | 8 🌐 | eggNOG-mapper (optional) | http://eggnog-mapper.embl.de/ → `results/annotation/eggnog/` | hours | | |
| [x] | 9 | AMR, virulence, MLST | `bash scripts/09_gene_searches.sh` | 10 min | | hits and which replicon |
| [x] | 10 | Tables + genome map | `bash scripts/10_annotation_summary.sh` | 5 min | | CDS, tRNA, rRNA counts |
| [ ] | 11 | Final tool versions | `bash scripts/record_versions.sh` | 2 min | | |
| [ ] | 11 | Commit results | `git add -A && git commit -m "…"` (then push) | 1 min | | |
| [~] | 11 | Write report PDF | Structure in GUIDE.md Part 11 | days | 2026-12-03 | Draft done: report/BIO191_capstone_report_draft.docx; gaps marked |
| [x] | Ext | AlphaFold: targets + AFDB look-up (optional) | `bash scripts/extras/alphafold/af_prepare.sh` | 1 min | 2026-12-03 | 45 targets (20 element, 25 genome-wide); 24 AFDB homolog models |
| [ ] | Ext 🌐 | AlphaFold: ColabFold on Google Colab (optional) | GUIDE.md Optional extras → `results/structure/colabfold_output/` | 2–4 h GPU | | ColabFold version, settings |
| [~] | Ext | AlphaFold: Foldseek + table + figure (optional) | `bash scripts/extras/alphafold/af_analyze.sh` | 10 min | 2026-12-03 | Tested on 24 AFDB homolog models: 4 supported, 2 tentative; rerun after ColabFold |

---

## 5. Session entries

Newest at the bottom. Copy the template for each work session.

### Entry template

```markdown
### YYYY-MM-DD HH:MM: <short title>
- **Goal:** what you set out to do
- **Ran:** script(s) or web tool(s); for scripts, see logs/RUN_JOURNAL.md (section <script> - <date>)
- **Settings changed:** e.g. THREADS 6→4, FINAL_PIPELINE=…, none
- **Results:** key numbers (contigs, N50, BUSCO C%, CheckM2, species, CDS count…)
- **Problems / fixes:** errors, re-runs, workarounds
- **Next:** the next step
```

### 2026-12-02 06:30: Setup complete

- **Goal:** Prepare the folder, tools and guide for the four-pipeline workflow.
- **Ran:** setup only (Section 3); no analysis on the real reads yet.
- **Settings changed:** `.wslconfig` 6 GB / 24 GB swap; `config.sh` defaults (THREADS=6, MEM_GB=5, `--nano-hq`).
- **Results:** all 10 environments installed and versions recorded; scripts tested on mock data.
- **Problems / fixes:** BUSCO solve out of memory → fixed by the WSL restart; QUAST `distutils` error → added `setuptools`; WSL needed `wsl --shutdown` (closing the window was not enough).
- **Next:** Part 1, `bash scripts/01_read_qc.sh`.

### 2026-12-02 06:31: Part 1 read QC

- **Goal:** QC, filter and trim both read sets (capstone task 1).
- **Ran:** `bash scripts/01_read_qc.sh`, twice. See `logs/RUN_JOURNAL.md`, sections `01_read_qc - 2026-12-02 06:31:23` (failed) and `06:33:38` (OK, about 4 min).
- **Settings changed:** none (Filtlong `--min_length 1000 --keep_percent 95`; fastp `--detect_adapter_for_pe --length_required 50`).
- **Results:**

  | Reads | Raw | After QC | Kept |
  |---|---|---|---|
  | ONT reads | 31,620 | 21,668 | 68.5% of reads |
  | ONT bases | 325,395,572 | 309,126,841 | 95.0% of bases (~55× of 5.58 Mb) |
  | ONT read N50 / mean Q | 20,671 bp / Q21.0 | 21,609 bp / Q22.0 | min length 500 → 2,390 bp |
  | ONT reads > Q20 | 81.6% | 87.2% | |
  | Illumina reads (R1+R2) | 13,909,890 | 13,738,150 | 98.8% |
  | Illumina bases | 2,100,393,390 | 2,056,620,548 | 97.9% (~368×) |
  | Illumina Q20 / Q30 | 98.8% / 95.2% | 99.1% / 95.9% | |
  | Illumina GC | 65.7% | 65.8% | |

  fastp removed 96,062 low-quality, 66,790 too-short, 8,644 N-rich and 244 adapter-dimer reads; it trimmed adapters from 486,529 reads (Nextera/Tn5 adapter `CTGTCTCTTATACACATCT`). Duplication was 11.4% and the insert-size peak 271 bp.
- **Comparison with the first run:** the ONT filtered set is identical (same Filtlong settings). fastp 1.4.0 kept 21,610 fewer reads than fastp 1.0.1 (13,738,150 vs 13,759,760), mostly from a stricter too-short count (66,790 vs 43,070) and a new adapter-dimer filter. Report the fastp version.
- **FastQC flags (raw and trimmed), all expected:**
  - *Per base sequence content* FAIL: Tn5/Nextera insertion bias in the first ~10 bases.
  - *Sequence duplication* FAIL: ~370× depth on a 5.6 Mb genome, so identical reads arise by chance.
  - *Per sequence GC* WARN: FastQC assumes a normal distribution; the genome is 66% GC.
  - *Per tile quality* FAIL: local flow-cell tile effects; only a small share of reads is affected.
  - *Overrepresented* WARN, raw R2 only: poly-G reads (0.19%), a two-colour chemistry artefact (instrument `LH00941`). Gone after fastp.
  - *Sequence length distribution* WARN, trimmed only: reads trimmed to 50–151 bp, expected.
- **Problems / fixes:** the first attempt failed at FastQC (exit 2, `unrecognized arguments: -o`). FastQC 0.13.0 has a new command line that only accepts `--outdir`; fixed in `scripts/01_read_qc.sh` and re-ran the whole script.
- **Next:** Part 2, `bash scripts/02_p1_flye_medaka.sh`.

### 2026-12-02 06:58: Pipeline 1 Flye result

- **Ran:** `bash scripts/02_p1_flye_medaka.sh` (started 06:39). Flye `--nano-hq` finished in 6 min; Medaka is running.
- **Results:** Flye gave **4 contigs** (5,592,704 bp): contig_1 3,139,262 bp (51×, linear, 66.78% GC), contig_4 118,622 bp (31×, linear, 64.97% GC), contig_5 8,353 bp (11×, repeat, 62.16% GC) and contig_2 2,326,467 bp (62×, **circular**, 66.58% GC). In the graph, contig_1 and contig_4 are joined by a 1.9 kb repeat (edge 3, 56×). 3,139,262 + 118,622 + ~1.9 kb ≈ the first run's single 3,257,901 bp circle.
- **Interpretation (to test):** the 118.6 kb piece has about half the chromosome's coverage and lower GC, consistent with a mobile element or plasmid that is integrated in some cells and a free circle in others. The first run's `--nano-raw` assembly collapsed this into one circle.
- **Decision pending:** check the reads across the junctions first (recommended), keep the 4-contig result, or re-run with `--nano-raw`.

### 2026-12-02 08:30: Overnight run started (unattended)

- **Instruction:** keep the pipelines running and resolve issues overnight. No pushes, no web steps.
- **Pipeline 1 finished** 08:28. Medaka took **1 h 44 min** on the CPU (estimate was 20–60 min). The Medaka assembly is `results/p1_flye/p1_flye_medaka.fasta`: contig_1 3,139,268 bp, contig_2 2,326,470 bp, contig_4 118,622 bp, contig_5 8,353 bp. Medaka changed lengths by only a few bp.
- **Element structure check** (`scripts/02b_structure_check.sh`, `scripts/junction_reads.py`): mapped the filtered ONT reads to the first run's single 3,257,901 bp circle, where the element sits at 1,505,893–1,624,515. The 1.9 kb repeat is a multi-copy sequence (11+ near-identical copies in the chromosome, likely an insertion sequence); one copy sits at the element's right border (1,622,574–1,624,523).

  | Reads (MAPQ ≥ 20, ≥ 2 kb anchors) | Count |
  |---|---|
  | Spanning a single-copy control locus (2.5 Mb) | 42 |
  | Running through the left border (element integrated) | 13 |
  | Running through the right border (element integrated) | 23 |
  | Jumping from the left border straight to the repeat copy (element deleted) | 8 |
  | Joining the element's end to its start (free circle) | **0** |

  A looser search confirmed it: all 8 reads linking the two borders are empty-site reads.
- **Interpretation:** a mixed population. Most cells carry the ~116.7 kb element in the chromosome; a minority (roughly 20–30%) have lost it, leaving one copy of the repeat; no free circular form is detectable. This fits the element's ~60% relative coverage and lower GC (65.0% vs 66.8%), which suggests a mobile or horizontally acquired region. The first run's single closed chromosome (`--nano-raw`) is the **majority structure**; the `--nano-hq` graph drew the minority (deleted) form as a separate loop.
- **Decision (overnight):** keep Pipeline 1/2 (`--nano-hq`) as planned *and* add variants **P1b** (Flye `--nano-raw` + Medaka, the handout's literal command) and **P2b** (+ Polypolish). They run before SPAdes, so the QC comparison includes a closed-chromosome candidate. The user should confirm the final choice.
- **Runner change:** `scripts/run_overnight.sh` was stopped (SIGKILL; Pipeline 2 kept running) and replaced by `scripts/run_overnight2.sh`: P2 → P1b → P2b → preliminary QC → P3 SPAdes → P4 Unicycler → final QC. Heavy steps retry with fewer threads. Per-step summary: `logs/overnight_status.tsv`.
- **Script fixes:** `THREADS`, `MEM_GB` and `FLYE_MODE` can be overridden from the environment; SPAdes resumes with `--restart-from last` (accepts new thread/memory values); Unicycler clears an incomplete run before retrying.

### 2026-12-02 14:30: P2 done; P1b shows the split is a Flye-version effect; switched to P1c/P2c

- **P2 (Polypolish on P1 Medaka)** finished 10:44: BWA alignments took ~5 min, but `polypolish filter` took **2 h 8 min** (large SAMs on 6 GB RAM, swapping). Polypolish changed only **12 positions** (contig_1: 8, contig_2: 4), so Medaka had already corrected almost everything. Output: `results/p2_polypolish/p2_flye_polypolish.fasta`.
- **P1b (Flye 2.9.7 `--nano-raw` + Medaka)** finished 14:26 (Flye 1 h 27 min, Medaka 2 h 14 min). Flye *again* split the replicon: contig_3 3,139,268 bp + contig_5 118,627 bp (linear) + contig_2 2,326,466 bp (circular). The first run's single circle was therefore **not** caused by `--nano-raw`; it comes from Flye 2.9.6 vs 2.9.7 (or run-to-run differences in repeat resolution).
- **P2b stopped** (14:28) as redundant: it would only polish the same split structure as P2. Partial output removed.
- **New P1c/P2c:** Medaka (`scripts/02d_p1c_integrated_medaka.sh`), then Polypolish (`scripts/03c_p2c_polypolish.sh`), on the **first run's Flye 2.9.6 assembly** (same filtered reads; integrated 3,257,901 bp chromosome + 2,326,466 bp replicon, both circular). This gives a polished assembly of the majority structure for the comparison.
- **Runner:** `scripts/run_overnight3.sh`: P1c → P2c → preliminary QC → P3 SPAdes → P4 Unicycler → final QC.

### 2026-12-02 17:36: Core pipelines first; extras set aside as optional (user request)

- **User request:** run only the four required pipelines to completion, keep their results separate, and leave the extras for later.
- **Stopped:** runner 3 and P2c (Polypolish on the integrated circle) at 17:30, mid-filter; partial output deleted.
- **Moved to optional extras:**
  - scripts → `scripts/extras/`: `element_structure_check.sh`, `junction_reads.py`, `p1b_flye_raw.sh`, `p2b_polypolish.sh`, `p1c_integrated_medaka.sh`, `p2c_polypolish.sh`, and the old runners;
  - outputs → `results/extras/` (`structure_check/`, `p1b_flye_raw/`, `p1c_integrated/`), `figures/extras/`, `report/tables/extras/`.
  - Finished extras kept: element read counts, P1b (`--nano-raw`) assembly, P1c (integrated, Medaka) assembly. Not yet run: P2c (`bash scripts/extras/p2c_polypolish.sh`, ~2.5 h).
- **QC change:** `scripts/06_assembly_qc.sh` now compares only the core four (P1 Medaka, P2, P3, P4) by default; `INCLUDE_EXTRAS=1` adds the extras.
- **Now running:** `scripts/run_core.sh` (started 17:36): P3 SPAdes → P4 Unicycler → core QC. Status lines in `logs/overnight_status.tsv`.

### 2026-12-02 18:50: Results-only .gitignore and large-file guard

- **Why:** preparing the repository for a GitHub Pages "digital twin" of the paper (abstract to conclusion). The old rules would have committed ~1.4 GB, mostly Unicycler's internal SPAdes read cache (`spades_assembly/.bin_reads`, 800 MB) and k-mer temp files.
- **New `.gitignore`:** organised in 13 sections. For each tool output folder it ignores everything (`dir/*`) and re-allows only result files (final FASTA, assembly graphs, `assembly_info.txt`, QC reports and summaries). Reads, alignments, indexes, `.fastg`, `.hdf`, databases, console logs and Bakta's large JSON are never committed. Result: ~71 MB of new results, no single file over 5.5 MB.
- **Guard:** `scripts/check_large_files.sh` runs as a pre-commit hook (`.githooks/pre-commit`, enabled with `git config core.hooksPath .githooks`). It blocks staged files over 25 MB and any reads/SAM/BAM. Tested with a 30 MB dummy file (blocked).
- **Status:** P3 SPAdes finished 18:09 in 33 min (761 contigs; 77 ≥ 1 kb, 5.46 Mb, N50 146.5 kb). P4 Unicycler running since 18:09.

### 2026-12-02 18:55: Commit history regrouped; GitHub Pages folder created

- **History:** local commits regrouped into logical batches (chore → archive move → environments → core scripts → extras → docs → results per part → logs → Pages site) with `git reset --mixed origin/main` and batch re-commits. Working files were not touched, so the running Unicycler job was unaffected. Files that are not part of the project record are kept out of git (listed in `.git/info/exclude`, which is never committed).
- **GitHub Pages folder `docs/`:** `index.html` (paper layout: Abstract to References, results filled in so far, yellow "Pending" blocks for the rest), `assets/css/style.css`, `assets/figures/`, `data/`, `.nojekyll` and `README.md` (how to enable Pages: Settings → Pages → branch `main`, folder `/docs`).
- **`scripts/build_site.sh`:** copies `figures/` and `report/tables/` into `docs/` and strips this PC's absolute paths from the public table copies. Read-only outside `docs/`.

### 2026-12-02 22:30: All four core pipelines done; QC comparison done

- **P3 SPAdes** (18:09, 33 min): 761 contigs; 77 ≥ 1 kb, 5,459,845 bp, N50 146,492 bp, largest 391,503 bp.
- **P4 Unicycler** (21:34, 3 h 25 min): 7 contigs (5 ≥ 1 kb), 5,583,969 bp. Contig 1: 3,139,270 bp, **circular**, depth 1.00×. Contig 2: 2,326,464 bp, **circular**, 1.17×. Contig 3: 111,931 bp, linear, **0.62×** (the element). Plus four small pieces (322–3,541 bp). Unicycler closed the chromosome *without* the element (the minority form), which is consistent with the read evidence.
- **QC failure and fix:** the first two QC attempts (21:35, 21:36) failed at BUSCO: `TypeError: only 0-dimensional arrays can be converted to Python scalars` in auto-lineage selection. Cause: BUSCO 5.8.3 with numpy 2.x / Python 3.13. Fix: rebuilt the separate `bio191-busco` environment with `python=3.11` and `numpy<2` (BUSCO 5.8.3, numpy 1.26.4). `06_assembly_qc.sh` now runs each tool independently and reports failures at the end, so one failure no longer skips CheckM2 and the heatmap.
- **QC results** (third attempt 21:38–22:28; CheckM2 database download ~19 min):

  | | P1 Flye+Medaka | P2 +Polypolish | P3 SPAdes | P4 Unicycler |
  |---|---|---|---|---|
  | Contigs (≥ 1 kb) | 4 (4) | 4 (4) | 77 (77) | 7 (5) |
  | Total length (bp) | 5,592,713 | 5,592,705 | 5,459,845 | 5,583,969 |
  | N50 (bp) | 3,139,268 | 3,139,264 | 146,492 | 3,139,270 |
  | BUSCO bacteria_odb12 | 100% C, 0% M | 100% C, 0% M | 100% C, 0% M | 100% C, 0% M |
  | BUSCO verrucomicrobiota_odb12 (auto-placed) | 67.5% C, 30.9% M | 67.5% | 67.3% | 67.5% |
  | CheckM2 completeness / contamination | 100% / 0.08% | 100% / 0.02% | 100% / 0.03% | 100% / 0.02% |
  | GC | 66.65% | 66.65% | 66.75% | 66.66% |

- **BUSCO caution:** auto-lineage placed the genome in Verrucomicrobiota (24/24 markers), which gives an apparently low 67.5%. The generic bacteria set and CheckM2 both show 100% completeness, so the low score reflects a doubtful lineage placement, not missing genes. Use MiGA's identification to choose the right lineage, then re-run BUSCO with `BUSCO_LINEAGE`.
- **Heatmap:** `figures/assembly_qc_heatmap.png` now shows both BUSCO sets labelled by lineage, and treats spreads under 0.5 percentage points (or under 1% for other metrics) as ties, so trivial differences are not coloured.
- **Next:** choose the final assembly (P2 is the strongest long-read hybrid; note the element question), `08_prepare_final.sh`, then the web steps (MiGA, Bakta, RASTk).

### 2026-12-02 22:45: Final assembly chosen: P2 (Flye --nano-hq + Medaka + Polypolish)

- **Decision (user):** P2 is the final genome. It has the most accurate bases (long-read assembly, Medaka, then Polypolish with ~368× Illumina), 100% CheckM2/BUSCO-bacteria completeness and 0.02% contamination. Trade-off noted: the 3.14 Mb replicon is not closed (the 118.6 kb element is a separate contig), whereas P4 closes both large replicons in the element-free form.
- **Upload file:** `bash scripts/08_prepare_final.sh` → `results/final/VH59KT_2_final.fasta` (5,592,705 bp, 66.65% GC). Contigs are now sorted largest first before renaming (script updated):

  | New name | Length (bp) | GC | Origin (P2 / Flye) |
  |---|---|---|---|
  | VH59KT_2_contig_1 | 3,139,264 | 66.78% | contig_1: large replicon, linear (element removed) |
  | VH59KT_2_contig_2 | 2,326,466 | 66.58% | contig_2: second replicon, circular |
  | VH59KT_2_contig_3 | 118,622 | 64.97% | contig_4: the 118.6 kb element |
  | VH59KT_2_contig_4 | 8,353 | 62.16% | contig_5: repeat fragment (11× multiplicity) |

- **For Bakta web:** do **not** tick "complete genome" (contigs 1, 3 and 4 are not circular).
- **Next:** web steps with this file: MiGA TypeMat, Bakta web, BV-BRC RASTk (fill in the web-tool log in GUIDE.md).

### 2026-12-02 23:15: Species identification: *Ralstonia solanacearum*

- **MiGA (TypeMat) was down.** Alternatives used: **PubMLST species identification (rMLST)** (web, by the user) gave ***Ralstonia solanacearum***, then a local ANI check against NCPPB type-material genomes of all three species in the *R. solanacearum* species complex (downloaded with NCBI Datasets `--from-type`; ANI with skani 0.4.0). Re-try MiGA TypeMat when it is back up (required by the capstone), and/or run TYGS (https://tygs.dsmz.de) as the type-strain-based alternative.
- **ANI results** (`report/tables/species_ani_type_strains.tsv`):

  | Type genome | ANI | Aligned fraction (ref / query) |
  |---|---|---|
  | *R. solanacearum* NCPPB 325 (type strain), GCF_015910705.1 | **96.17%** | 77.1% / 77.9% |
  | *R. solanacearum* K60 (type strain, other assembly), GCF_002251695.1 | 95.84% | 75.9% / 78.4% |
  | *R. syzygii* subsp. *celebesensis* LMG 27706, GCF_054491995.1 | 91.91% | 66.6% / 61.9% |
  | *R. pseudosolanacearum* GMI1000, GCF_000009125.1 | 91.45% | 63.9% / 66.4% |
  | *R. pseudosolanacearum* LMG 9673 (type strain), GCF_024925465.1 | 91.03% | 62.1% / 63.2% |

- **Interpretation:** above the 95–96% species boundary only for *R. solanacearum* (sensu stricto, the species that corresponds to phylotype II of the complex); ~4–5 points below for the other two species. It agrees with rMLST and with the genome architecture (large chromosome plus a ~2.3 Mb second replicon, the "megaplasmid"; ~66.7% GC).
- **Config:** `REF_ACCESSION=GCF_015910705.1` (type strain NCPPB 325; a 19-contig draft, so QUAST misassembly counts against it are only indicative), `BUSCO_LINEAGE=burkholderiaceae_odb12` (705 markers). AMRFinderPlus has no *Ralstonia* organism option, so `AMR_ORGANISM` stays empty. The earlier auto-lineage BUSCO run is kept in `results/qc_compare/busco_autolineage/`.
- **Running:** `07_get_reference.sh` (done) then `06_assembly_qc.sh` with the reference and the Burkholderiaceae lineage.
- **For Bakta web / RASTk:** genus *Ralstonia*, species *solanacearum*, strain Bud11.

### 2026-12-02 23:45: QC with reference, Bakta annotation, gene searches, summaries

- **QC with the type strain** (`06_assembly_qc.sh`, 23:13–23:40): QUAST against NCPPB 325 (GCF_015910705.1) and BUSCO `burkholderiaceae_odb12`. BUSCO for P1 failed once on a transient network error (`urllib` error fetching the dataset versions file); re-run with the new `scripts/rerun_busco.sh p1_flye_medaka` (23:41, OK).

  | | P1 | P2 | P3 | P4 |
  |---|---|---|---|---|
  | BUSCO burkholderiaceae_odb12 C / M | 99.6% / 0.1% | 99.6% / 0.1% | 99.4% / 0.3% | 99.6% / 0.1% |
  | ANI to NCPPB 325 | 96.17% | 96.17% | 96.17% | 96.17% |
  | QUAST mismatches / indels per 100 kbp | 3,019 / 111.9 | 3,020 / 111.9 | 3,012 / 110.5 | 3,020 / 111.9 |
  | QUAST misassemblies / genome fraction | 205 / 73.9% | 205 / 73.9% | 153 / 73.4% | 206 / 73.9% |

  The reference is a different strain (96% ANI, ~77% aligned), so mismatches, indels and "misassemblies" mostly reflect real strain differences. They are not assembly errors and should not be reported as error rates.
- **Bakta web** (user submitted; results downloaded on the PC through Bakta's API with the job link, 14 files in `results/annotation/bakta_web/`). Bakta 1.12.2, DB v6.0 full, 9 min run. 4,868 CDS, 58 tRNA, 1 tmRNA, 9 rRNA, 10 ncRNA, 10 ncRNA regions, 15 pseudogenes, 277 hypotheticals, 2 oriC, 0 CRISPR; coding density 87.9%. Bakta renamed contigs to `contig_1`–`contig_4` (same order as the final FASTA). No strain name was entered in Bakta.
- **Gene searches** (`09_gene_searches.sh`, 23:40–23:42):
  - mlst: no scheme for *Ralstonia* (`-`).
  - AMRFinderPlus `--plus`: 1 hit, *blaOXA* class D β-lactamase on contig_2 (2.33 Mb replicon), 67.8% identity: a distant family member, most likely intrinsic.
  - ABRicate CARD: *ceoB* (efflux pump component) on contig_1, 80.5% identity: intrinsic efflux homolog.
  - ABRicate VFDB: 0 hits (VFDB is built from human and animal pathogens).
- **Plant-pathogen virulence systems** (keyword search of the Bakta annotation; `report/tables/virulence_systems_bakta.tsv`): type III secretion apparatus (32 keyword hits; Bakta names most apparatus genes `sct*`; counts are approximate and include some flagellar export proteins; `hrcA` is a heat-shock regulator, not T3SS), **57 type III effector (Rip/Avr) genes** (39 on contig_1, 17 on contig_2, 1 on the element), EPS genes (*epsA, B, E, F, G, P*), cell-wall-degrading enzymes (*egl*, *pglA*, *pgu1*), master virulence regulator *phcA*, type VI secretion (*tssA*–*tssM*), type IV pili and flagella.
- **The 118.6 kb element (contig_3):** 96 CDS (12 hypothetical) including IS21-family ISRso19 and IS3-family transposases, a type III effector, a glucanase and a lectin-domain secreted protein, with lower GC throughout (genome map). This is consistent with a mobile genomic island.
- **Summaries** (`10_annotation_summary.sh`): `report/tables/feature_summary.tsv`, `functional_annotation.tsv` (4,868 CDS; 55.5% with gene name, 48.4% with COG, 25.4% GO, 22.5% KEGG, 20.4% EC; 6.0% hypothetical), `cog_category_counts.tsv` (top: E amino acid metabolism 260, M cell envelope 206, K transcription 205), `figures/genome_map.png`.
- **Still to do:** RASTk on BV-BRC (user), MiGA TypeMat when back up, report writing.

### 2026-12-02 23:55: Pushed to GitHub

- **Login:** this PC had no GitHub credentials, so the GitHub CLI (`gh` 2.106.0, environment `envs/gh.yml`) was installed and logged in as `alexgaaranes` through GitHub's device flow (approved by the user from their laptop). Only this repository uses it: `credential.https://github.com.helper` is set in the repo's local git config. The token is stored in plain text in `~/.config/gh/hosts.yml` on this PC; run `gh auth logout` to remove it.
- **Push:** `git push origin main`: 25 commits, `69dd1a9..a0d12b7`, fast-forward. Verified on GitHub: 27 commits on `main`, all authored by alexgaaranes; `docs/` present; repository public.

### 2026-12-03 00:00: GitHub Pages live

- Enabled through the GitHub API (`gh api -X POST repos/alexgaaranes/BIO191-Capstone/pages`, source `main` `/docs`). The first build from commit `14b9e24` took 35 s; HTTPS is enforced.
- **Site:** https://alexgaaranes.github.io/BIO191-Capstone/. Checked: the page, stylesheet, figures (QC heatmap, genome map, assembly graphs) and data tables all return HTTP 200.
- Link added to `README.md` and `docs/README.md`. Later pushes that change `docs/` rebuild the site automatically.

### 2026-12-03 00:05: Flowchart, polish and report draft

- **Figures:** `figures/workflow_flowchart.png/.svg` (Methods flowchart, `scripts/make_flowchart.py`; boxes coloured by data type, tool versions and key settings shown) and `figures/cog_categories.png` (CDS per COG category, `scripts/make_cog_chart.py`).
- **Polish:** the Flye graph is now labelled as shared by Pipelines 1 and 2 (polishing changes bases, not structure; note added to GUIDE.md Part 3). Web-tool versions are recorded in `report/tables/web_tool_versions.tsv` (Bakta 1.12.2 / DB v6.0 full; PubMLST rMLST; MiGA unavailable; RASTk pending). The Pages site now shows the flowchart (replacing the text diagram) and the COG chart.
- **Report draft:** `report/report.md` (source) → `report/BIO191_capstone_report_draft.docx` via `scripts/build_report.sh` (pandoc, environment `envs/report.yml`). Capstone structure: Abstract, Introduction, Methods (with flowchart and software table), Results (7 tables, 7 figures), Discussion, Conclusion, Data availability, 31 references. About 4,350 words. Gaps are marked **[TO FILL]** (authors, isolate source and host, wet-lab methods, local context, accession numbers) and **[PENDING]** (RASTk, MiGA).
- **Next:** authors fill the gaps; RASTk results; MiGA retry; export to PDF.

### 2026-12-03 20:00: Extension set up: protein structure prediction (AlphaFold)

- **Goal (optional extension):** suggest functions for proteins Bakta left unnamed, using predicted 3D structures. Runs separately from the core workflow; scripts in `scripts/extras/alphafold/`, results in `results/structure/`, how-to in GUIDE.md (Optional extras > Extension: protein structure prediction).
- **Compute decision:** AlphaFold cannot run on this PC (no CUDA GPU in WSL, 8 GB RAM), so predictions run on Google Colab with **ColabFold** (AlphaFold2, MMseqs2 MSAs). Target selection, AFDB look-up, Foldseek search and summaries run locally in the new environment `bio191-structure` (`envs/structure.yml`; Foldseek 11.b853a93).
- **Targets (`af_prepare.sh`):** 45 proteins, 14,206 residues. Tier A: 20 proteins on the 118.6 kb mobile element (12 hypothetical, 5 DUF-family, the type III effector, 2 secreted / signal-peptide). Tier B: the 25 longest hypothetical proteins elsewhere (289–813 aa).
- **AlphaFold DB look-up:** 24 of 45 targets have a UniRef90 cluster member in UniProt with an AFDB model (none identical; real identity 90.7–99.7%, coverage 84.7–100%; AFDB mean pLDDT 35–95). Saved as a first look; our own ColabFold models will be the result.
- **Foldseek databases:** PDB and AFDB/Swiss-Prot downloaded to `databases/foldseek/` (`af_foldseek_dbs.sh`; not in git).
- **Next:** run the ColabFold batch notebook on `results/structure/colabfold_input/` (user, Colab), put the output in `results/structure/colabfold_output/`, then `bash scripts/extras/alphafold/af_analyze.sh` and write the putative functions by hand.
- **Analysis test on the AFDB homolog models (preliminary, 2026-12-03 20:30):** `af_analyze.sh` ran end to end on the 24 AFDB homolog models (Foldseek vs PDB + AFDB/Swiss-Prot). 4 **supported** and 2 **tentative** matches; 18 no match; 21 targets wait for ColabFold. Notable: the element's DUF2875 protein (NHEMNC_04904) matches **type VI lipase adapter Tla3** (TM 0.60), next to the element's Vgr and Tle3 lipase effector genes, so the element likely carries a T6SS effector module; NHEMNC_03813 matches **T6SS immunity protein Tsi7** (TM 0.79); NHEMNC_01344 matches a ***Photorhabdus* lectin (PHL)** (TM 0.62). Not for the report until confirmed on our own ColabFold models. Rule refined: the best hit is the one with the highest query TM-score among hits with probability ≥0.5, because Foldseek probability saturates at 1.0 for small shared domains.
- **ColabFold inputs uploaded (2026-12-03 20:55):** all 45 per-protein FASTA files are in Google Drive `MyDrive/bio191_colabfold/input/` (sizes checked against the local copies). Next: open the ColabFold batch notebook and run it with `input_dir = /content/drive/MyDrive/bio191_colabfold/input`, `result_dir = /content/drive/MyDrive/bio191_colabfold/output`.

### 2026-12-04 03:00: Extension: comparison with the published Bu-D11 genome (replaces AlphaFold as the main extension)

- **Why:** the AlphaFold route needs hours of Colab GPU time. This takes ~5 minutes locally and answers a weakness of the paper: against the type strain, QUAST correctness numbers mostly measure strain differences.
- **Reference:** GCA_058934665.1, *R. solanacearum* Bu-D11, NCBI "Complete Genome", released 2026-07-05; chromosome CM179542.1 (3,257,901 bp) + plasmid pMega JBZYVV010000001.1 (2,326,465 bp); Autocycler 0.4.0; ONT PromethION + Illumina NextSeq; **same BioSample (SAMN61028615) and BioProject (PRJNA1480403)** as our reads. Caveat: same isolate and probably the same reads, different assembler, so this is agreement between two assembly methods, not an independent truth set.
- **Script:** `scripts/extras/same_strain/ss_compare.sh` (QUAST -r, skani, minimap2 -x asm5 placement; summary by `ss_summarize.py`). Tables: `report/tables/extras/same_strain_comparison.tsv`, `same_strain_contig_placement.tsv`.
- **Result, all four pipelines vs the published genome:**

  | | P1 Flye+Medaka | P2 +Polypolish | P3 SPAdes | P4 Unicycler |
  |---|---|---|---|---|
  | Genome fraction | 100.000% | 100.000% | 97.728% | 99.943% |
  | NGA50 | 3,139,268 | 3,139,264 | 131,611 | 3,139,270 |
  | Misassemblies | 0 | 0 | 1 | 0 |
  | Mismatches / 100 kb | 0.00 | 0.00 | 0.07 | 0.41 |
  | Indels / 100 kb | 0.20 | **0.04** | 0.09 | 0.05 |
  | ANI | 100.00 | 100.00 | 100.00 | 100.00 |

  P2 is the most accurate: no mismatches and about 2 indels in 5.6 Mb (P1 has ~11 indels, so Polypolish removed about 80% of what Medaka left). P4 has the most mismatches (~23). P3 misses 2.3% of the genome (repeats it cannot resolve). This confirms the P2 choice on correctness, which the type-strain comparison could not do (there, all four showed ~3,020 mismatches/100 kb).
- **Where our contigs sit:**
  - contig_1 (3,139,264) + contig_3 (118,622, the element) = the published chromosome. contig_1 aligns to CM179542.1 at 9–2,107,435 and 2,226,088–3,257,891, and contig_3 fills the gap exactly (2,107,457–2,226,061). **The published chromosome is the integrated form**, which matches our junction-read result (36 reads integrated vs 8 excised) and has the same length as our first run's single closed circle (3,257,901 bp).
  - contig_2 (2,326,466, circular) = pMega (2,326,465), rotated to a different start.
  - **contig_4 (8,353 bp, Tn3-family transposon) is redundant:** it aligns end to end at 3 places already present in contigs 1 and 2 (chromosome 465.7 kb and 1,719 kb; pMega 1,046 kb). It is Flye's collapsed repeat contig, an extra copy, not new sequence. It explains our extra 8.3 kb (5,592,705 vs 5,584,366 bp) and the duplication ratio of 1.001.
- **Open decision (user):** keep contig_4 in the final assembly with a note, or drop it and re-run Bakta. Bakta's 6 CDS on it (integrase, IS3 and Tn3 transposases) duplicate genes already annotated elsewhere.
- **Decision (user, 2026-12-04):** keep contig_4 and explain it. Note added to `report/report.md` (final assembly paragraph) and the Pages site (`docs/index.html`); the final FASTA and Bakta annotation are unchanged.
