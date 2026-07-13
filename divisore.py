#!/usr/bin/env python3

from pathlib import Path
import zipfile
import re

# ======================================================
# CONFIGURAZIONE
# ======================================================

MAX_SIZE_MB = 19
MAX_SIZE = MAX_SIZE_MB * 1024 * 1024

# ======================================================
# RICERCA ZIP
# ======================================================

SCRIPT_DIR = Path(__file__).resolve().parent

# Ignora i file già generati (_part_001.zip, ecc.)
zip_files = [
    f for f in SCRIPT_DIR.glob("*.zip")
    if not re.search(r"_part_\d+\.zip$", f.name, re.IGNORECASE)
]

zip_files = sorted(zip_files)

if len(zip_files) == 0:
    print("❌ Nessun file ZIP trovato nella cartella dello script.")
    input("\nPremi INVIO per uscire...")
    raise SystemExit

if len(zip_files) == 1:
    INPUT_ZIP = zip_files[0]
    print(f"ZIP trovato: {INPUT_ZIP.name}")
else:
    print("Trovati più ZIP:\n")

    for i, f in enumerate(zip_files, start=1):
        size_mb = f.stat().st_size / 1024 / 1024
        print(f"{i}. {f.name} ({size_mb:.1f} MB)")

    while True:
        try:
            scelta = int(input("\nSeleziona il numero dello ZIP da dividere: "))
            if 1 <= scelta <= len(zip_files):
                INPUT_ZIP = zip_files[scelta - 1]
                break
        except ValueError:
            pass

        print("Scelta non valida.")

OUTPUT_FOLDER = INPUT_ZIP.parent

print(f"\nInput : {INPUT_ZIP.name}")
print(f"Limite: {MAX_SIZE_MB} MB per ZIP\n")

# ======================================================
# SPLIT ZIP
# ======================================================

with zipfile.ZipFile(INPUT_ZIP, "r") as zin:

    files = zin.infolist()

    part = 1
    current_size = 0
    copied_files = 0

    output_zip = OUTPUT_FOLDER / f"{INPUT_ZIP.stem}_part_{part:03d}.zip"

    zout = zipfile.ZipFile(
        output_zip,
        "w",
        compression=zipfile.ZIP_DEFLATED,
    )

    print(f"Creazione {output_zip.name}")

    for info in files:

        size = info.compress_size

        if current_size > 0 and current_size + size > MAX_SIZE:

            zout.close()

            print(
                f"  -> completato ({current_size / 1024 / 1024:.2f} MB)"
            )

            part += 1
            current_size = 0

            output_zip = OUTPUT_FOLDER / f"{INPUT_ZIP.stem}_part_{part:03d}.zip"

            zout = zipfile.ZipFile(
                output_zip,
                "w",
                compression=zipfile.ZIP_DEFLATED,
            )

            print(f"Creazione {output_zip.name}")

        data = zin.read(info.filename)
        zout.writestr(info, data)

        current_size += size
        copied_files += 1

    zout.close()

    print(
        f"  -> completato ({current_size / 1024 / 1024:.2f} MB)"
    )

# ======================================================
# FINE
# ======================================================

print("\n========================================")
print("Operazione completata")
print(f"File copiati : {copied_files}")
print(f"ZIP creati   : {part}")
print(f"Cartella     : {OUTPUT_FOLDER}")
print("========================================")

input("\nPremi INVIO per uscire...")