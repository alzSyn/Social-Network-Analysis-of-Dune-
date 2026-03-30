# Social Network Analysis of Dune

## Project Overview
This project focuses on a Social Network Analysis (SNA) of the character interactions in the movies *Dune: Part One (2021)* and *Dune: Part Two (2024)*. The primary objective is to evaluate and visualize how the social structure, alliances, and character centralities shift before and after a pivotal narrative event: the collapse of House Atreides.

## How the SNA Was Conducted

1. **Data Ingestion:** Reading the raw PDF screenplays of both movies (`dune-2021.pdf` and `dune-part-two-read-the-screenplay.pdf`).
2. **Entity Extraction & Normalization:** Using predefined character aliases and mapping them to their primary identifiers (e.g., "PAUL", "MUAD'DIB", and "USUL" all map to "Paul"). Characters are also classified into distinct faction groups like Atreides, Harkonnen, Fremen, etc.
3. **Interaction Mapping:** The Python script (`preprocess_dune_network.py`) scans text windows page by page to identify character co-occurrences. When two characters appear in the same text snippet, an edge representing an interaction is recorded.
4. **Phase Segmentation:** The script temporally segments these interactions into two datasets:
   - **Before Phase:** Interactions happening prior to the Harkonnen attack.
   - **After Phase:** Interactions occurring post-collapse throughout the remainder of the story.
5. **Data Export:** The script aggregates these unweighted co-occurrences, applies edge weights based on interaction frequency, and exports them to structured `Nodes` and `Edges` CSV files format compatible with Gephi.
6. **Network Visualization:** The CSV files are imported into Gephi to map the layouts, color nodes by faction, and visually demonstrate the dynamics of the Dune character network.