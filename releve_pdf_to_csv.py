#!/usr/bin/env python3
"""
releve_pdf_to_csv.py

Convertit TOUS les relevés de compte bancaire CCF (PDF) d'un répertoire
en fichiers CSV (un CSV par PDF).
"""

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import pdfplumber

# --- Regex et constantes (inchangées) ---
DATE_RE = re.compile(r"^\d{2}/\d{2}$")
DATE_VALEUR_RE = re.compile(r"^\d{2}/\d{2}/\d{4}$")
AMOUNT_WORD_RE = re.compile(r"^\d{1,3},\d{2}$")
THOUSAND_GROUP_RE = re.compile(r"^\d{3},\d{2}$")
LEADING_DIGITS_RE = re.compile(r"^\d{1,3}$")
THOUSAND_GAP_MAX = 10

NOISE_PATTERNS = [
    re.compile(r"^Émis le", re.IGNORECASE),
    re.compile(r"Relevé COMPTE CHEQUES", re.IGNORECASE),
    re.compile(r"^Compte\s+\d", re.IGNORECASE),
    re.compile(r"^Page\s+\d+/\d+", re.IGNORECASE),
    re.compile(r"Titulaire\(s\) du compte", re.IGNORECASE),
    re.compile(r":féR", re.IGNORECASE),
    re.compile(r"elsim[ÉE]", re.IGNORECASE),
]

SOLDE_LABEL_RE = re.compile(
    r"(ANCIEN SOLDE (?:CRÉDITEUR|DÉBITEUR)|NOUVEAU SOLDE (?:CRÉDITEUR|DÉBITEUR))",
    re.IGNORECASE,
)
END_OF_TABLE_RE = re.compile(r"TOTAL DES OP[ÉE]RATIONS DU RELEV[ÉE]", re.IGNORECASE)

# --- Fonctions auxiliaires (inchangées) ---
def is_noise(line_text: str) -> bool:
    return any(p.search(line_text) for p in NOISE_PATTERNS)

def group_words_into_lines(words):
    lines = defaultdict(list)
    for w in words:
        lines[round(w["top"], 1)].append(w)
    return [sorted(lines[top], key=lambda w: w["x0"]) for top in sorted(lines.keys())]

def extract_amount(rest_words):
    if not rest_words or not AMOUNT_WORD_RE.match(rest_words[-1]["text"]):
        return None, None, rest_words

    amount_words = [rest_words[-1]]
    if (
        len(rest_words) >= 2
        and THOUSAND_GROUP_RE.match(rest_words[-1]["text"])
        and LEADING_DIGITS_RE.match(rest_words[-2]["text"])
    ):
        gap = rest_words[-1]["x0"] - rest_words[-2]["x1"]
        if gap < THOUSAND_GAP_MAX:
            amount_words = [rest_words[-2], rest_words[-1]]

    amount_str = "".join(w["text"] for w in amount_words)
    value = float(amount_str.replace(",", "."))
    desc_words = rest_words[: -len(amount_words)]
    return value, amount_words[-1], desc_words

# --- Fonction principale de parsing (inchangée) ---
def parse_pdf(pdf_path: Path):
    transactions = []
    check_totals = {"debit": 0.0, "credit": 0.0}

    with pdfplumber.open(str(pdf_path)) as pdf:
        for page in pdf.pages:
            words = page.extract_words(x_tolerance=1)
            lines = group_words_into_lines(words)

            debit_x1 = credit_x1 = None
            in_table = False
            current = None
            stop = False

            for ws in lines:
                if stop:
                    break

                texts = [w["text"] for w in ws]
                if not texts:
                    continue
                line_text = " ".join(texts)

                # Calibrage des colonnes
                if "Débit" in texts and "Crédit" in texts and "Date" in texts:
                    for w in ws:
                        if w["text"] == "Débit":
                            debit_x1 = w["x1"]
                        if w["text"] == "Crédit":
                            credit_x1 = w["x1"]
                    in_table = True
                    continue

                if not in_table:
                    continue

                if END_OF_TABLE_RE.search(line_text):
                    stop = True
                    continue

                if is_noise(line_text):
                    continue

                # Ligne de solde
                if SOLDE_LABEL_RE.search(line_text):
                    if current:
                        transactions.append(current)
                        current = None
                    value, _amt_word, desc_words = extract_amount(ws)
                    transactions.append(
                        {
                            "date": "",
                            "date_valeur": "",
                            "operation": " ".join(w["text"] for w in desc_words),
                            "debit": "",
                            "credit": f"{value:.2f}" if value is not None else "",
                            "details": "",
                        }
                    )
                    continue

                # Nouvelle transaction
                if len(texts) >= 2 and DATE_RE.match(texts[0]) and DATE_VALEUR_RE.match(texts[1]):
                    if current:
                        transactions.append(current)

                    rest_words = ws[2:]
                    value, amt_word, desc_words = extract_amount(rest_words)

                    debit, credit = "", ""
                    if value is not None and debit_x1 is not None and credit_x1 is not None:
                        x1 = amt_word["x1"]
                        if abs(x1 - credit_x1) < abs(x1 - debit_x1):
                            credit = f"{value:.2f}"
                            check_totals["credit"] += value
                        else:
                            debit = f"{value:.2f}"
                            check_totals["debit"] += value

                    current = {
                        "date": texts[0],
                        "date_valeur": texts[1],
                        "operation": " ".join(w["text"] for w in desc_words),
                        "debit": debit,
                        "credit": credit,
                        "details": "",
                    }
                    continue

                # Ligne de détail
                if current is not None:
                    if current["details"]:
                        current["details"] += " | " + line_text
                    else:
                        current["details"] = line_text

            if current:
                transactions.append(current)
                current = None

    return transactions, check_totals

# --- Écriture du CSV (inchangée) ---
def write_csv(transactions, out_path: Path):
    fieldnames = ["date", "date_valeur", "operation", "debit", "credit", "details"]
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
        writer.writerow(
            {
                "date": "Date",
                "date_valeur": "Date de valeur",
                "operation": "Opération",
                "debit": "Débit",
                "credit": "Crédit",
                "details": "Détails",
            }
        )
        for tx in transactions:
            writer.writerow(tx)

# --- Nouvelle fonction pour traiter tous les PDF d'un répertoire ---
def process_directory(directory: Path):
    pdf_files = list(directory.glob("*.pdf"))
    if not pdf_files:
        print("Aucun fichier PDF trouvé dans le répertoire.", file=sys.stderr)
        return

    for pdf_file in pdf_files:
        print(f"\nTraitement de {pdf_file.name}...")
        out_path = pdf_file.with_suffix(".csv")

        transactions, check_totals = parse_pdf(pdf_file)
        if not transactions:
            print(f"  Attention : aucune transaction détectée dans {pdf_file.name}.", file=sys.stderr)
            continue

        write_csv(transactions, out_path)
        print(f"  {len(transactions)} lignes écrites dans {out_path.name}")
        print(
            f"  Contrôle : total débit = {check_totals['debit']:.2f} € | "
            f"total crédit = {check_totals['credit']:.2f} €"
        )

# --- Point d'entrée ---
def main():
    parser = argparse.ArgumentParser(
        description="Convertit TOUS les relevés PDF d'un répertoire en CSV."
    )
    parser.add_argument(
        "directory",
        type=Path,
        default=Path.cwd(),
        nargs="?",
        help="Répertoire contenant les PDF (par défaut : répertoire courant)",
    )
    args = parser.parse_args()

    if not args.directory.exists():
        sys.exit(f"Erreur : répertoire introuvable : {args.directory}")

    process_directory(args.directory)

if __name__ == "__main__":
    main()