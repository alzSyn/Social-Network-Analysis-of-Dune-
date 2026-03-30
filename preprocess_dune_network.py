import pandas as pd
import fitz  # PyMuPDF
import re
from itertools import combinations
import os

print("Starting Dune Network Dataset Generation (Movie Screenplays Only)...")

# Character Mapping and Normalization (Expanded to include minor named characters)
CHARACTER_MAP = {
    "PAUL ATREIDES": "Paul", "PAUL": "Paul", "USUL": "Paul", "MUAD'DIB": "Paul", "MUADDIB": "Paul", "MAHDI": "Paul", "LISSAN AL-GAIB": "Paul",
    "LADY JESSICA": "Jessica", "JESSICA": "Jessica", "JESSICA ATREIDES": "Jessica",
    "DUKE LETO": "Leto", "LETO ATREIDES": "Leto", "LETO": "Leto", "LETO ATREIDES I": "Leto",
    "GURNEY HALLECK": "Gurney", "GURNEY": "Gurney",
    "DUNCAN IDAHO": "Duncan", "DUNCAN": "Duncan", "IDAHO": "Duncan",
    "THUFIR HAWAT": "Thufir", "THUFIR": "Thufir", "HAWAT": "Thufir",
    "WELLINGTON YUEH": "Yueh", "DR. YUEH": "Yueh", "YUEH": "Yueh", "DOCTOR YUEH": "Yueh",
    "BARON VLADIMIR HARKONNEN": "Baron Harkonnen", "THE BARON": "Baron Harkonnen", "BARON HARKONNEN": "Baron Harkonnen", "BARON": "Baron Harkonnen", "VLADIMIR HARKONNEN": "Baron Harkonnen",
    "PITER DE VRIES": "Piter", "PITER": "Piter",
    "GLOSSU RABBAN": "Rabban", "RABBAN": "Rabban", "BEAST RABBAN": "Rabban",
    "FEYD-RAUTHA HARKONNEN": "Feyd-Rautha", "FEYD-RAUTHA": "Feyd-Rautha", "FEYD": "Feyd-Rautha",
    "LIET KYNES": "Liet-Kynes", "DR. KYNES": "Liet-Kynes", "KYNES": "Liet-Kynes", "LIET": "Liet-Kynes",
    "STILGAR": "Stilgar",
    "CHANI": "Chani", "CHANI KYNES": "Chani",
    "JAMIS": "Jamis",
    "REVEREND MOTHER MOHIAM": "Mohiam", "MOHIAM": "Mohiam", "GAIUS HELEN MOHIAM": "Mohiam", "REVEREND MOTHER": "Mohiam",
    "EMPEROR SHADDAM IV": "Shaddam IV", "SHADDAM": "Shaddam IV", "SHADDAM CORRINO IV": "Shaddam IV", "EMPEROR": "Shaddam IV",
    "PRINCESS IRULAN": "Irulan", "IRULAN": "Irulan", "IRULAN CORRINO": "Irulan",
    "LADY MARGOT FENRING": "Margot Fenring", "MARGOT": "Margot Fenring", "MARGOT FENRING": "Margot Fenring", "LADY FENRING": "Margot Fenring",
    "SHISHAKLI": "Shishakli",
    "ALIA ATREIDES": "Alia", "ALIA": "Alia",
    "SHADOUT MAPES": "Shadout Mapes", "MAPES": "Shadout Mapes",
    "REVEREND MOTHER RAMALLO": "Ramallo", "RAMALLO": "Ramallo",
    "LIEUTENANT LANVILLE": "Lanville", "LANVILLE": "Lanville",
    "KORBA": "Korba", "OTHEYM": "Otheym", "NEFUD": "Nefud", "IAKIN NEFUD": "Nefud"
}

# Node Groups
NODE_GROUPS = {
    "Paul": "Atreides", "Jessica": "Atreides", "Leto": "Atreides", "Gurney": "Atreides",
    "Duncan": "Atreides", "Thufir": "Atreides", "Yueh": "Atreides", "Alia": "Atreides", "Lanville": "Atreides",
    "Baron Harkonnen": "Harkonnen", "Piter": "Harkonnen", "Rabban": "Harkonnen", "Feyd-Rautha": "Harkonnen", "Nefud": "Harkonnen",
    "Liet-Kynes": "Fremen", "Stilgar": "Fremen", "Chani": "Fremen", "Jamis": "Fremen", "Shishakli": "Fremen", "Shadout Mapes": "Fremen", "Ramallo": "Fremen", "Korba": "Fremen", "Otheym": "Fremen",
    "Mohiam": "Bene Gesserit", "Margot Fenring": "Bene Gesserit",
    "Shaddam IV": "Corrino", "Irulan": "Corrino"
}

MOVIE_CHARACTERS = set(NODE_GROUPS.keys())
edges = []

def parse_pdf_cooccurrences(pdf_path, is_after_phase=False):
    doc = fitz.open(pdf_path)
    pages_text = [page.get_text("text").upper() for page in doc]
    doc.close()
    
    patterns = [(norm, re.compile(r'\b' + re.escape(alias) + r'\b')) for alias, norm in CHARACTER_MAP.items()]
    
    for i in range(len(pages_text) - 1):
        window_text = pages_text[i] + " " + (pages_text[i+1])
        
        present_chars = set()
        for norm, pattern in patterns:
            if norm in MOVIE_CHARACTERS and pattern.search(window_text):
                present_chars.add(norm)
                
        local_phase = "Before"
        if is_after_phase:
            local_phase = "After"
        else:
            if i > 85: 
                if not any(c in present_chars for c in ["Leto", "Piter", "Yueh"]):
                    local_phase = "After"
        
        for c1, c2 in combinations(present_chars, 2):
            edges.append({"Source": c1, "Target": c2, "Weight": 1, "Phase": local_phase})

if os.path.exists("dune-2021.pdf"):
    print("Parsing dune-2021.pdf for character interactions...")
    parse_pdf_cooccurrences("dune-2021.pdf", is_after_phase=False)
    
if os.path.exists("dune-part-two-read-the-screenplay.pdf"):
    print("Parsing dune-part-two-read-the-screenplay.pdf for character interactions...")
    parse_pdf_cooccurrences("dune-part-two-read-the-screenplay.pdf", is_after_phase=True)

df_edges = pd.DataFrame(edges)

if not df_edges.empty:
    df_edges = df_edges[df_edges['Source'] != df_edges['Target']]

    sorted_pairs = df_edges.apply(lambda row: tuple(sorted([row['Source'], row['Target']])), axis=1)
    df_edges['Source'] = sorted_pairs.apply(lambda x: x[0])
    df_edges['Target'] = sorted_pairs.apply(lambda x: x[1])

    df_edges_agg = df_edges.groupby(['Source', 'Target', 'Phase'])['Weight'].sum().reset_index()

    df_before = df_edges_agg[df_edges_agg['Phase'] == 'Before'].drop(columns=['Phase'])
    df_after = df_edges_agg[df_edges_agg['Phase'] == 'After'].drop(columns=['Phase'])

    print(f"Edges 'Before' collapse: {len(df_before)}")
    print(f"Edges 'After' collapse: {len(df_after)}")

    df_before.to_csv("dune_edges_before.csv", index=False)
    df_after.to_csv("dune_edges_after.csv", index=False)

    active_nodes_before = set(df_before['Source']).union(set(df_before['Target']))
    nodes_before = [{"Id": n, "Label": n, "Group": NODE_GROUPS[n]} for n in active_nodes_before]
    pd.DataFrame(nodes_before).to_csv("dune_nodes_before.csv", index=False)

    active_nodes_after = set(df_after['Source']).union(set(df_after['Target']))
    nodes_after = [{"Id": n, "Label": n, "Group": NODE_GROUPS[n]} for n in active_nodes_after]
    pd.DataFrame(nodes_after).to_csv("dune_nodes_after.csv", index=False)

    print("Exported 4 Gephi files: dune_edges_before.csv, dune_nodes_before.csv, dune_edges_after.csv, dune_nodes_after.csv")
else:
    print("No edges found!")
