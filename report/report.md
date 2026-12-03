---
title: "Hybrid genome assembly and annotation of *Ralstonia solanacearum* isolate VH59KT_2 (strain Bud11)"
subtitle: "BIO 191 Capstone Project: Whole-Genome Sequence Analysis and Annotation"
author: "[TO FILL: author names and student numbers]"
date: "December 2026"
---

> **Draft status.** Everything below comes from the project's recorded outputs (`report/tables/`, `figures/`, `logs/RUN_JOURNAL.md`, `PROJECT_LOG.md`). Text in **[TO FILL: …]** needs information only the authors have; sections marked **[PENDING: …]** wait for results that are not in yet (RASTk, MiGA). Delete this box before submission.

# Abstract

*Ralstonia solanacearum* causes bacterial wilt, one of the most destructive plant diseases worldwide. We sequenced isolate VH59KT_2 (strain Bud11) with Oxford Nanopore R10.4.1 long reads (≈55× after filtering) and Illumina 2 × 151 bp short reads (≈368× after trimming). We assembled the genome with four strategies: long reads only (Flye with Medaka), a long-read-first hybrid (adding Polypolish), short reads only (SPAdes) and a short-read-first hybrid (Unicycler). All four assemblies were complete and clean (CheckM2 100% completeness, ≤ 0.08% contamination; BUSCO Burkholderiaceae 99.4–99.6% complete). They differed mainly in contiguity: N50 3.14 Mb for the long-read and hybrid assemblies against 146 kb for SPAdes. The final assembly (Flye, Medaka and Polypolish) is 5,592,705 bp with 66.65% GC in four contigs: a 3.14 Mb chromosome-sized contig, a closed 2.33 Mb second replicon, a 118.6 kb element and an 8.4 kb repeat. The isolate was identified as *R. solanacearum* (rMLST; 96.17% average nucleotide identity to the type strain NCPPB 325, against ≤ 91.9% to *R. pseudosolanacearum* and *R. syzygii*). Bakta annotated 4,868 protein-coding genes, 58 tRNAs, 9 rRNAs and 10 ncRNAs. The genome carries the virulence repertoire of this pathogen: a type III secretion system with 57 effector genes, exopolysaccharide synthesis, plant cell-wall-degrading enzymes and the master regulator *phcA*. Only intrinsic resistance determinants were found. Long-read evidence showed that the 118.6 kb element, which carries insertion sequences and a type III effector, is integrated in most cells and absent from a minority. This points to an active mobile genomic island. **[PENDING: one sentence on RASTk subsystems once available.]**

**Keywords:** *Ralstonia solanacearum*; bacterial wilt; hybrid genome assembly; Oxford Nanopore; Illumina; genome annotation; type III effectors

# 1. Introduction

The *Ralstonia solanacearum* species complex (RSSC) is a group of soil-borne, vascular plant pathogens that cause bacterial wilt in hundreds of plant species, including tomato, potato, eggplant, pepper, tobacco and banana. It is ranked among the most important plant-pathogenic bacteria for both science and economics (Mansfield et al. 2012). The complex is genetically diverse. It is divided into four phylotypes, which were reclassified into three species (Safni et al. 2014): *R. pseudosolanacearum* (phylotypes I and III), *R. solanacearum* (phylotype II) and *R. syzygii* (phylotype IV). Separating these species from genome sequences is now routine through average nucleotide identity (ANI) to type strains.

RSSC genomes typically have two large replicons, a chromosome of about 3.5–3.9 Mb and a "megaplasmid" of about 1.9–2.3 Mb, with a high GC content of about 66–67% (Salanoubat et al. 2002; Genin & Denny 2012). Their virulence depends on a well-studied set of systems. A *hrp*-encoded type III secretion system injects a large repertoire of effector proteins (Rip effectors; Peeters et al. 2013) into plant cells. Extracellular polysaccharide (EPS) blocks the xylem, cell-wall-degrading enzymes act on host tissue, and the PhcA quorum-sensing regulator coordinates the virulence program (Genin & Denny 2012).

Complete bacterial genomes are now best produced by combining long reads, which span repeats and close replicons, with accurate short reads, which correct individual bases (Wick et al. 2023). This project follows the BIO 191 workflow from reads to an annotated genome. We (i) assessed and cleaned the reads, (ii) assembled the genome with four strategies and compared their quality, (iii) identified the organism, (iv) annotated the genome structurally and functionally, and (v) interpreted its organisation and gene content.

**[TO FILL: Source of isolate Bud11 (host plant, location, date, who isolated it, why it was sequenced). Add one or two sentences on why this isolate or region matters, e.g. local crop losses.]**

# 2. Methods

The full workflow is shown in Figure 1. Every command, its software environment, run time and exit status were logged automatically (`logs/RUN_JOURNAL.md`), and all scripts, environment files and results are in the project repository (Data availability). Tool versions are listed in Table 1.

![**Figure 1.** Analysis workflow. Colours mark data type: nanopore (green), Illumina (blue), hybrid (purple), quality control (grey), identification and annotation (orange).](../figures/workflow_flowchart.png){width=95%}

## 2.1 Sequencing data

Genomic DNA from strain Bud11 was sequenced on an Oxford Nanopore R10.4.1 flow cell (basecalled with Dorado, model `dna_r10.4.1_e8.2_400bps_sup@v4.3.0`) and on an Illumina instrument (2 × 151 bp paired-end). **[TO FILL: DNA extraction method, library kits, sequencing facility.]** No subsampling was applied: all reads that passed quality control were used.

## 2.2 Read quality control

Nanopore reads were summarised with NanoPlot and filtered with Filtlong (`--min_length 1000 --keep_percent 95`). Illumina reads were checked with FastQC before and after trimming with fastp (`--detect_adapter_for_pe --length_required 50`). Read statistics were computed with SeqKit.

## 2.3 Genome assembly

Four assembly pipelines, adapted from the course protocol, were run on the same cleaned reads:

- **Pipeline 1 (long reads only).** Flye with `--nano-hq` (chosen over the course's `--nano-raw` because the reads are R10.4.1 SUP data at ≈Q21), followed by Medaka long-read polishing with the bacterial model (`--bacteria`).
- **Pipeline 2 (long-read-first hybrid).** The Pipeline 1 assembly was polished with Illumina reads. Each mate file was aligned separately with BWA-MEM (`-a`, keeping all alignments), filtered with `polypolish filter` and corrected with `polypolish polish` (Wick & Holt 2022).
- **Pipeline 3 (short reads only).** SPAdes in `--isolate` mode. Contigs of at least 1 kb were kept for comparison.
- **Pipeline 4 (short-read-first hybrid).** Unicycler, building a SPAdes graph from the Illumina reads and bridging repeats with the filtered nanopore reads.

Assembly graphs were drawn with Bandage. Because of the 8 GB of RAM available, SPAdes and Unicycler were given a 5 GB memory cap with swap as backup.

## 2.4 Assembly quality assessment

All four assemblies were compared with QUAST, BUSCO and CheckM2. BUSCO was first run with automatic lineage selection and then, after species identification, with the Burkholderiaceae dataset (`burkholderiaceae_odb12`, 705 markers). QUAST was run against the *R. solanacearum* type-strain genome NCPPB 325 (GCF_015910705.1). Because this reference is a different strain, reference-based error counts were used only to compare pipelines. The metrics were combined into a comparison table and heatmap. The final assembly was chosen on contiguity, completeness and base accuracy; its contigs were sorted by length and renamed `VH59KT_2_contig_1`–`4`.

## 2.5 Species identification

The capstone protocol specifies MiGA's TypeMat classification (Rodriguez-R et al. 2018). The MiGA server was unavailable during the analysis **[TO FILL / PENDING: re-try result]**, so the final assembly was classified with PubMLST species identification (ribosomal MLST; Jolley et al. 2012). The result was confirmed by ANI (skani; Shaw & Yu 2023) against type-material genomes of all three species in the complex, downloaded from NCBI with NCBI Datasets (`--from-type`). An ANI of at least 95–96% to a type strain was taken as evidence of the same species (Richter & Rosselló-Móra 2009; Jain et al. 2018).

## 2.6 Genome annotation

The final assembly was annotated with Bakta on its web server, using the full database (genus *Ralstonia*, species *solanacearum*, translation table 11; not marked complete because two of the four contigs are linear). Feature counts per contig, a table of functionally annotated genes (gene name, product, EC, GO, COG, KEGG) and COG category counts were extracted from Bakta's GFF3 and TSV files with custom Python scripts. A circular genome map was drawn with pyCirclize. The genome was also annotated with RASTk on BV-BRC (Brettin et al. 2015; Olson et al. 2023) **[PENDING: settings and results]**.

## 2.7 Resistance, virulence and typing

Resistance genes were searched with AMRFinderPlus (`--plus`, using Bakta's protein, nucleotide and GFF3 files) and ABRicate against CARD. Virulence genes were searched with ABRicate against VFDB, and sequence types with mlst. Because VFDB covers human and animal pathogens, plant-pathogen virulence systems were also found by searching the Bakta annotation for gene names and products of the type III secretion system and its effectors, EPS synthesis, cell-wall-degrading enzymes, the *phc* regulators, type VI secretion, type IV pili and flagella.

## 2.8 Structure of the 118.6 kb element

To test whether the 118.6 kb element is integrated in the chromosome, the filtered nanopore reads were mapped with minimap2 to an assembly in which the element is integrated. Reads (MAPQ ≥ 20, ≥ 2 kb anchors) were counted if they ran through each border of the element (integrated), joined the chromosome across the site without it (absent) or joined the element's end to its start (free circle). Counts were compared with reads spanning a single-copy control locus.

**Table 1.** Software used.

| Step | Software (version) |
|---|---|
| Read QC | NanoPlot 1.48.0; Filtlong 0.3.1; FastQC 0.13.0; fastp 1.4.0; SeqKit 2.14.0 |
| Assembly and polishing | Flye 2.9.7; Medaka 2.3.0; BWA 0.7.19; samtools 1.24; Polypolish 0.7.1; SPAdes 4.3.0; Unicycler 0.5.1; Bandage 0.9.0 |
| Assembly QC | QUAST 5.3.0; BUSCO 5.8.3; CheckM2 1.1.0 |
| Identification | PubMLST rMLST (web); NCBI Datasets 18.42.0; skani 0.4.0; minimap2 (Medaka environment) |
| Annotation | Bakta 1.12.2 web (database v6.0, full); RASTk on BV-BRC **[PENDING: version]** |
| Gene searches | AMRFinderPlus 3.12.8; ABRicate 1.4.0 (VFDB, CARD); mlst 2.35.0 |
| Figures and tables | Python 3.11, pandas, matplotlib, pyCirclize 1.10.1 |

# 3. Results

## 3.1 Read quality

The nanopore run produced 31,620 reads (325.4 Mb; read N50 20.7 kb; mean quality Q21.0). Filtering kept 21,668 reads and 95.0% of the bases (309.1 Mb, ≈55×; N50 21.6 kb; mean Q22.0; 87% of reads above Q20). Illumina sequencing produced 13.91 million reads (2.10 Gb). fastp kept 98.8% of them (13.74 million reads, 2.06 Gb, ≈368×) and raised Q30 from 95.2% to 95.9%; GC was 65.8% (Table 2). FastQC flags for per-base sequence content, duplication and per-sequence GC were expected for a transposase-based (Nextera-type) library sequenced deeply from a high-GC genome. A small fraction of poly-G reads (0.19% of raw R2), typical of two-colour chemistry, was removed by fastp.

**Table 2.** Reads before and after quality control.

| Reads | Raw | After QC |
|---|---|---|
| Nanopore reads / bases | 31,620 / 325.4 Mb | 21,668 / 309.1 Mb |
| Nanopore read N50 / mean quality | 20,671 bp / Q21.0 | 21,609 bp / Q22.0 |
| Illumina reads / bases | 13,909,890 / 2.10 Gb | 13,738,150 / 2.06 Gb |
| Illumina Q30 / GC | 95.2% / 65.7% | 95.9% / 65.8% |
| Estimated depth (5.59 Mb genome) | — | ONT ≈55×; Illumina ≈368× |

## 3.2 Assemblies and their quality

The four pipelines gave assemblies of similar size and identical completeness, but different contiguity (Table 3, Figure 2). The long-read assemblies (P1, P2) had four contigs, including a closed 2.33 Mb replicon. Unicycler (P4) closed both large replicons. SPAdes (P3) broke the genome into 77 contigs of at least 1 kb (761 in total), with N50 146 kb, as expected when short reads cannot bridge repeats such as rRNA operons and insertion sequences. Medaka had already corrected most nanopore errors: Polypolish changed only 12 bases. CheckM2 estimated 100% completeness for every assembly, with contamination of 0.02–0.08%, and BUSCO found 99.4–99.6% of the 705 Burkholderiaceae markers complete, with no duplicates.

**Table 3.** Assembly comparison.

| Metric | P1 Flye + Medaka | P2 P1 + Polypolish | P3 SPAdes | P4 Unicycler |
|---|---|---|---|---|
| Contigs (≥ 1 kb) | 4 (4) | 4 (4) | 77 (77) | 7 (5) |
| Total length (bp) | 5,592,713 | 5,592,705 | 5,459,845 | 5,583,969 |
| Largest contig / N50 (bp) | 3,139,268 | 3,139,264 | 391,503 / 146,492 | 3,139,270 |
| Circular replicons | 2.33 Mb | 2.33 Mb | none | 3.14 Mb, 2.33 Mb |
| GC (%) | 66.65 | 66.65 | 66.75 | 66.66 |
| BUSCO Burkholderiaceae complete / missing (%) | 99.6 / 0.1 | 99.6 / 0.1 | 99.4 / 0.3 | 99.6 / 0.1 |
| CheckM2 completeness / contamination (%) | 100 / 0.08 | 100 / 0.02 | 100 / 0.03 | 100 / 0.02 |
| ANI to type strain NCPPB 325 (%) | 96.17 | 96.17 | 96.17 | 96.17 |

![**Figure 2.** Assembly quality comparison of the four pipelines (QUAST, BUSCO, CheckM2). Colour runs from best (green) to worst (red) within each row; grey marks ties (spread < 0.5 percentage points for percentages, < 1% otherwise) or neutral rows.](../figures/assembly_qc_heatmap.png){width=95%}

Against the type-strain reference, all assemblies showed about 3,000 mismatches and 111 indels per 100 kbp, about 205 "misassemblies" (153 for SPAdes) and 74% genome fraction. These values match the expected divergence between two strains at 96% ANI and are not assembly errors. Automatic BUSCO lineage selection placed the genome in Verrucomicrobiota, which gave a misleadingly low 67.5% completeness for every assembly. The generic bacterial set (100%) and the correct Burkholderiaceae set (99.6%) show the genome is complete.

![**Figure 3.** Assembly graphs drawn with Bandage. (a) Flye graph shared by Pipelines 1 and 2: the 2.33 Mb replicon closes into a circle, while the larger replicon is split at the 118.6 kb element. (b) SPAdes graph (Pipeline 3), fragmented at repeats. (c) Unicycler graph (Pipeline 4): both large replicons close, and the element remains a separate contig.](../figures/p1_flye_graph.png){width=60%}

![](../figures/p3_spades_graph.png){width=60%}

![](../figures/p4_unicycler_graph.png){width=60%}

We chose the Pipeline 2 assembly as the final genome for its base accuracy (long-read assembly with both long- and short-read polishing). Its contigs, numbered largest first, are: contig_1, 3,139,264 bp (66.78% GC; carries the two predicted origins of replication); contig_2, 2,326,466 bp (66.58% GC, circular); contig_3, the 118,622 bp element (64.97% GC); and contig_4, an 8,353 bp repeat fragment (62.16% GC). Contig_4 is not new sequence. It is a Tn3-family transposon (integrase, IS3 and Tn3 transposase genes) that occurs three times in the genome, and Flye reported it as a separate contig in addition to the copies already inside contig_1 and contig_2. Aligned against the published genome of this strain (GCA_058934665.1), it matches end to end at those three loci (chromosome near 466 kb and 1,719 kb; megaplasmid near 1,046 kb). We kept it in the deposited assembly so that the annotation matches the assembler's output, but it accounts for the extra 8.3 kb in our total length (5,592,705 bp vs 5,584,366 bp published) and its 6 genes duplicate genes annotated elsewhere; feature counts in Table 6 include it.

## 3.3 A 118.6 kb element present in most cells

The assemblers resolved the larger replicon differently. Flye 2.9.7 (in both `--nano-hq` and `--nano-raw` modes) split it at a 118.6 kb element joined by a 1.9 kb repeat that occurs in more than ten copies in the genome. An earlier Flye 2.9.6 run produced one closed 3.26 Mb circle with the element integrated, and Unicycler closed a 3.14 Mb circle without it. The element has about 60% of the chromosome's read depth and lower GC. Read evidence explains the differences (Table 4): 13–23 reads ran through the element's borders (integrated), 8 reads joined the chromosome across the site without it, and none joined the element into a free circle, against 42 reads at a single-copy control locus.

**Table 4.** Long reads supporting each structure of the element.

| Structure | Reads |
|---|---|
| Single-copy control locus (expected spanning depth) | 42 |
| Element integrated, left border spanned | 13 |
| Element integrated, right border spanned | 23 |
| Element absent (chromosome joined across the site) | 8 |
| Element as a free circle | 0 |

## 3.4 Species identification

PubMLST rMLST identified the isolate as *Ralstonia solanacearum*. ANI confirmed this: the genome shares 96.17% ANI (77% aligned) with the *R. solanacearum* type strain NCPPB 325 and 95.84% with another assembly of the same type strain (K60). It shares only 91.03–91.91% with type material of *R. pseudosolanacearum* (LMG 9673, GMI1000) and *R. syzygii* subsp. *celebesensis* (LMG 27706) (Table 5). The isolate therefore belongs to *R. solanacearum* sensu stricto, the species corresponding to phylotype II. **[PENDING: MiGA TypeMat result, if the server becomes available.]**

**Table 5.** ANI to type-material genomes of the *R. solanacearum* species complex.

| Genome | ANI (%) | Aligned fraction (%) |
|---|---|---|
| *R. solanacearum* NCPPB 325 (type strain), GCF_015910705.1 | **96.17** | 77.1 |
| *R. solanacearum* K60 (type strain, second assembly), GCF_002251695.1 | 95.84 | 75.9 |
| *R. syzygii* subsp. *celebesensis* LMG 27706, GCF_054491995.1 | 91.91 | 66.6 |
| *R. pseudosolanacearum* GMI1000, GCF_000009125.1 | 91.45 | 63.9 |
| *R. pseudosolanacearum* LMG 9673 (type strain), GCF_024925465.1 | 91.03 | 62.1 |

## 3.5 Genome annotation

Bakta annotated 4,868 protein-coding sequences, 58 tRNAs, 9 rRNAs, 1 tmRNA, 10 ncRNAs and 10 ncRNA regions, together with 15 pseudogenes and 2 origins of replication. It found no CRISPR arrays. Coding density was 87.9% (Table 6, Figure 4). Of the CDS, 55.5% have a gene name and 6.0% remain hypothetical. Functional assignments cover 48.4% of CDS with a COG, 25.4% with GO terms, 22.5% with KEGG orthologs and 20.4% with EC numbers (`report/tables/functional_annotation.tsv`). The most frequent COG categories are amino acid transport and metabolism (E, 260 CDS), cell wall/membrane/envelope biogenesis (M, 206) and transcription (K, 205), followed by translation (J, 192), energy production (C, 175) and signal transduction (T, 172) (Figure 5).

**Table 6.** Features annotated by Bakta, by contig.

| Feature | contig_1 (3.14 Mb) | contig_2 (2.33 Mb) | contig_3 (118.6 kb) | contig_4 (8.4 kb) | Total |
|---|---|---|---|---|---|
| CDS | 2,710 | 2,057 | 96 | 6 | 4,869\* |
| tRNA | 20 | 38 | 0 | 0 | 58 |
| rRNA | 6 | 3 | 0 | 0 | 9 |
| ncRNA | 6 | 4 | 0 | 0 | 10 |
| tmRNA | 0 | 1 | 0 | 0 | 1 |
| Origin of replication (oriC) | 2 | 0 | 0 | 0 | 2 |

\*Counted from GFF3 records; Bakta's summary reports 4,868 CDS.

![**Figure 4.** Circular genome map of the two large replicons and the 118.6 kb element. Rings from outside: CDS on the forward and reverse strands, rRNA/tRNA, GC content deviation and GC skew. The element (right) has lower GC along its whole length.](../figures/genome_map.png){width=100%}

![**Figure 5.** Genes per COG functional category (2,358 of 4,868 CDS carry a COG assignment; a gene can carry more than one category).](../figures/cog_categories.png){width=80%}

**[PENDING: RASTk results: feature counts compared with Bakta (`report/tables/rast_feature_summary.tsv`) and the top SEED subsystems.]**

## 3.6 Virulence, resistance and typing

The genome encodes the main virulence systems of *R. solanacearum* (Table 7). These include 57 genes annotated as type III effectors (Rip/Avr), the type III secretion apparatus, EPS biosynthesis genes (*epsA*, *B*, *E*, *F*, *G*, *P*), cell-wall-degrading enzymes (endoglucanase *egl*, polygalacturonases *pglA* and *pgu1*) and the quorum-sensing master regulator *phcA*. A type VI secretion system, type IV pili and flagella are also present. The 118.6 kb element carries 96 CDS, among them IS21-family (ISRso19) and IS3-family transposases, a type III effector, a glucanase and a lectin-domain secreted protein.

AMRFinderPlus detected only a distant class D β-lactamase (*blaOXA*, 67.8% identity, on contig_2), and ABRicate/CARD only an efflux-pump component homolog (*ceoB*, 80.5% identity, on contig_1). Both are most likely intrinsic rather than acquired. VFDB returned no hits, and mlst has no scheme for *Ralstonia*.

**Table 7.** Virulence systems in the Bakta annotation (keyword search; counts are approximate).

| System | CDS | Examples |
|---|---|---|
| Type III effectors (Rip / Avr) | 57 | *ripC1, ripD, ripG7, ripN, ripO1, ripZ, avrA* |
| Type III secretion apparatus | ≈32 | *hrpB, hrpB1, hrpB2, hrpD5, sctC, sctJ, sctL* |
| Exopolysaccharide (EPS) | 7 | *epsA, epsB, epsE, epsF, epsG, epsP* |
| Plant cell-wall-degrading enzymes | 6 | *egl, pglA, pgu1* |
| Virulence regulator | 1 | *phcA* |
| Type VI secretion | 15 | *tssA–tssM* |
| Type IV pili / flagella | 32 / 48 | *pil*; *flg, fli, flh* |

# 4. Discussion

**Choice of assembly strategy.** The comparison reproduces the trade-offs taught in the course. Short reads alone (P3) gave accurate but fragmented contigs that break at repeats. Long reads alone (P1) gave few, large contigs, and adding short-read polishing (P2) improved base accuracy without changing structure. With ≈55× of high-accuracy R10.4.1 reads, Medaka alone brought the assembly close to its final accuracy; Polypolish changed only 12 bases. The short-read-first hybrid (P4) produced the most closed replicons. All assemblies were equally complete, so contiguity and base accuracy decided the choice. N50 alone would not have separated P1, P2 and P4.

**Structural heterogeneity explains assembler disagreement.** Two assemblers and two Flye versions gave three different structures for the larger replicon. The read counts show why: the culture contains both forms, with the 118.6 kb element integrated in most cells and absent in about 20–30%. Each assembler resolves such a mixture in its own way, by collapsing it into the majority form, splitting at the repeat, or closing the minority form. The element's lower GC, its transposases and the type III effector it carries suggest a horizontally acquired, mobile genomic island. Its loss from part of the population hints at ongoing genome plasticity, which in *R. solanacearum* can affect host range and virulence. The absence of free circular forms suggests the excised element is not maintained.

**Quality metrics need context.** Two metrics would have been misleading without context. BUSCO's automatic lineage selection placed this genome in Verrucomicrobiota and reported only 67.5% completeness. Reference-based QUAST metrics against a strain at 96% ANI reported thousands of "mismatches". Choosing the right lineage (Burkholderiaceae, 99.6%) and reading QUAST's numbers as strain divergence avoids both traps. CheckM2 gave a consistent picture throughout.

**Biology of the isolate.** The isolate is *R. solanacearum* sensu stricto (phylotype II). Its genome has the typical two-replicon architecture and the full virulence toolkit of a bacterial wilt pathogen, including 57 annotated type III effectors. Effector repertoires determine which plant genotypes a strain can infect, and are targets for breeding resistant crops. The absence of acquired antimicrobial resistance genes is expected for a plant pathogen. **[TO FILL: relate to the isolate's host and source; e.g. whether phylotype II strains (including the potato brown rot and banana Moko lineages) are relevant to your region.]**

**Limitations.** (1) MiGA TypeMat could not be used; identification relied on rMLST and ANI to type strains. (2) RASTk results are pending. (3) Virulence-gene counts come from keyword searches of the annotation, not curated alignments, and are approximate. (4) The larger replicon is not closed in the final assembly because of the element's mixed state. (5) The sequevar and the exact subgroup within phylotype II were not determined.

**Potential applications.** The annotated genome can (i) provide markers for diagnosing *R. solanacearum* phylotype II in field samples, (ii) define the effector repertoire for predicting interactions with resistant host varieties, (iii) contribute to surveillance and comparative genomics of bacterial wilt populations, and (iv) be used to study the 118.6 kb element as a model of genome plasticity. **[TO FILL: applications specific to your study context.]**

# 5. Conclusion

We produced a high-quality hybrid genome of *Ralstonia solanacearum* strain Bud11: 5.59 Mb, 66.65% GC, 100% complete by CheckM2 and 99.6% by BUSCO. It contains 4,868 annotated genes, including a complete virulence repertoire with 57 type III effectors and only intrinsic resistance genes. Comparing four assembly strategies showed that long-read and hybrid approaches resolve genome structure far better than short reads alone. It also showed that disagreement between assemblers can reflect real heterogeneity in the culture: here, a mobile 118.6 kb island integrated in most but not all cells. **Next steps:** add the RASTk and MiGA results, determine the phylotype II sequevar (e.g. from the *egl* gene), close the larger replicon with deeper long-read coverage, and compare the effector repertoire with other phylotype II genomes.

# Data availability

Scripts, environment files, results, figures and a full command log are available at <https://github.com/alexgaaranes/BIO191-Capstone>; an interactive summary is at <https://alexgaaranes.github.io/BIO191-Capstone/>. Raw reads are not stored in the repository. **[TO FILL: SRA/ENA accession numbers if the reads and assembly are deposited.]**

# References

1. Alcock BP, et al. (2023). CARD 2023: expanded curation, support for machine learning, and resistome prediction at the Comprehensive Antibiotic Resistance Database. *Nucleic Acids Res* 51:D690–D699.
2. Andrews S (2010). FastQC: a quality control tool for high throughput sequence data. Babraham Bioinformatics.
3. Bankevich A, et al. (2012). SPAdes: a new genome assembly algorithm and its applications to single-cell sequencing. *J Comput Biol* 19:455–477.
4. Brettin T, et al. (2015). RASTtk: a modular and extensible implementation of the RAST algorithm for building custom annotation pipelines and annotating batches of genomes. *Sci Rep* 5:8365.
5. Chen S, et al. (2018). fastp: an ultra-fast all-in-one FASTQ preprocessor. *Bioinformatics* 34:i884–i890.
6. Chklovski A, et al. (2023). CheckM2: a rapid, scalable and accurate tool for assessing microbial genome quality using machine learning. *Nat Methods* 20:1203–1212.
7. De Coster W, Rademakers R (2023). NanoPack2: population-scale evaluation of long-read sequencing data. *Bioinformatics* 39:btad311.
8. Feldgarden M, et al. (2021). AMRFinderPlus and the Reference Gene Catalog facilitate examination of the genomic links among antimicrobial resistance, stress response, and virulence. *Sci Rep* 11:12728.
9. Genin S, Denny TP (2012). Pathogenomics of the *Ralstonia solanacearum* species complex. *Annu Rev Phytopathol* 50:67–89.
10. Gurevich A, et al. (2013). QUAST: quality assessment tool for genome assemblies. *Bioinformatics* 29:1072–1075.
11. Jain C, et al. (2018). High throughput ANI analysis of 90K prokaryotic genomes reveals clear species boundaries. *Nat Commun* 9:5114.
12. Jolley KA, et al. (2012). Ribosomal multilocus sequence typing: universal characterization of bacteria from domain to strain. *Microbiology* 158:1005–1015.
13. Jolley KA, Bray JE, Maiden MCJ (2018). Open-access bacterial population genomics: BIGSdb software, the PubMLST.org website and their applications. *Wellcome Open Res* 3:124.
14. Kolmogorov M, et al. (2019). Assembly of long, error-prone reads using repeat graphs. *Nat Biotechnol* 37:540–546.
15. Li H, Durbin R (2009). Fast and accurate short read alignment with Burrows–Wheeler transform. *Bioinformatics* 25:1754–1760.
16. Liu B, et al. (2022). VFDB 2022: a general classification scheme for bacterial virulence factors. *Nucleic Acids Res* 50:D912–D917.
17. Manni M, et al. (2021). BUSCO update: novel and streamlined workflows along with broader and deeper phylogenetic coverage for scoring of eukaryotic, prokaryotic, and viral genomes. *Mol Biol Evol* 38:4647–4654.
18. Mansfield J, et al. (2012). Top 10 plant pathogenic bacteria in molecular plant pathology. *Mol Plant Pathol* 13:614–629.
19. Olson RD, et al. (2023). Introducing the Bacterial and Viral Bioinformatics Resource Center (BV-BRC): a resource combining PATRIC, IRD and ViPR. *Nucleic Acids Res* 51:D678–D689.
20. Peeters N, et al. (2013). Repertoire, unified nomenclature and evolution of the Type III effector gene set in the *Ralstonia solanacearum* species complex. *BMC Genomics* 14:859.
21. Richter M, Rosselló-Móra R (2009). Shifting the genomic gold standard for the prokaryotic species definition. *Proc Natl Acad Sci USA* 106:19126–19131.
22. Rodriguez-R LM, et al. (2018). The Microbial Genomes Atlas (MiGA) webserver: taxonomic and gene diversity analysis of Archaea and Bacteria at the whole genome level. *Nucleic Acids Res* 46:W282–W288.
23. Safni I, et al. (2014). Polyphasic taxonomic revision of the *Ralstonia solanacearum* species complex. *Int J Syst Evol Microbiol* 64:3087–3103.
24. Salanoubat M, et al. (2002). Genome sequence of the plant pathogen *Ralstonia solanacearum*. *Nature* 415:497–502.
25. Schwengers O, et al. (2021). Bakta: rapid and standardized annotation of bacterial genomes via alignment-free sequence identification. *Microb Genom* 7:000685.
26. Shaw J, Yu YW (2023). Fast and robust metagenomic sequence comparison through sparse chaining with skani. *Nat Methods* 20:1661–1665.
27. Shen W, et al. (2016). SeqKit: a cross-platform and ultrafast toolkit for FASTA/Q file manipulation. *PLoS One* 11:e0163962.
28. Wick RR, et al. (2015). Bandage: interactive visualization of de novo genome assemblies. *Bioinformatics* 31:3350–3352.
29. Wick RR, et al. (2017). Unicycler: resolving bacterial genome assemblies from short and long sequencing reads. *PLoS Comput Biol* 13:e1005595.
30. Wick RR, Holt KE (2022). Polypolish: short-read polishing of long-read bacterial genome assemblies. *PLoS Comput Biol* 18:e1009802.
31. Wick RR, Judd LM, Holt KE (2023). Assembling the perfect bacterial genome using Oxford Nanopore and Illumina sequencing. *PLoS Comput Biol* 19:e1010905.

Software without a journal article: Filtlong, Medaka (Oxford Nanopore Technologies), ABRicate and mlst (T. Seemann) and pyCirclize (GitHub repositories).
