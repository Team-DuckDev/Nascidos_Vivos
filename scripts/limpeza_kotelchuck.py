import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "processed" / "nascidos_vivos_ce.csv"
OUTPUT = ROOT / "data" / "processed" / "nascidos_vivos_ce_analitico.csv"
REPORT = ROOT / "data" / "processed" / "relatorio_limpeza_kotelchuck.csv"

SELECT_COLUMNS = [
    "KOTELCHUCK",
    "IDADEMAE",
    "ESCMAE",
    "ESTCIVMAE",
    "PARIDADE",
    "RACACORMAE",
    "CODMUNRES",
]


def is_integer_in(value, valid_values):
    try:
        return int(value) in valid_values
    except (TypeError, ValueError):
        return False


def is_number_in_range(value, minimum, maximum):
    try:
        number = int(value)
        return minimum <= number <= maximum
    except (TypeError, ValueError):
        return False


def write_report(counts):
    with REPORT.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["etapa", "registros"])
        writer.writeheader()
        for etapa, registros in counts:
            writer.writerow({"etapa": etapa, "registros": registros})


def main():
    with INPUT.open("r", newline="", encoding="utf-8-sig") as input_file:
        reader = csv.DictReader(input_file)
        rows = list(reader)

    counts = [("base_original", len(rows))]
    counts.append(("selecionar_variaveis_relevantes", len(rows)))
    cleaned = []

    for row in rows:
        if is_integer_in(row["KOTELCHUCK"], {1, 2, 3, 4, 5}):
            cleaned.append(row)
    counts.append(("manter_kotelchuck_1_a_5_remover_ignorados_invalidos", len(cleaned)))

    cleaned = [
        row
        for row in cleaned
        if is_number_in_range(row["IDADEMAE"], 10, 98)
        and is_integer_in(row["ESCMAE"], {1, 2, 3, 4, 5})
        and is_integer_in(row["ESTCIVMAE"], {1, 2, 3, 4, 5})
        and is_integer_in(row["PARIDADE"], {0, 1})
        and is_integer_in(row["RACACORMAE"], {1, 2, 3, 4, 5})
        and row["CODMUNRES"].strip().isdigit()
        and row["CODMUNRES"].strip().startswith("23")
    ]
    counts.append(("remove_independentes_invalidos", len(cleaned)))

    fieldnames = SELECT_COLUMNS + ["ADEQUACAO_PRENATAL", "CAPITAL_INTERIOR"]

    with OUTPUT.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=fieldnames)
        writer.writeheader()

        for row in cleaned:
            output_row = {column: row[column] for column in SELECT_COLUMNS}
            output_row["ADEQUACAO_PRENATAL"] = int(
                int(row["KOTELCHUCK"]) in {4, 5}
            )
            output_row["CAPITAL_INTERIOR"] = (
                "Capital" if row["CODMUNRES"].strip() == "230440" else "Interior"
            )
            writer.writerow(output_row)

    counts.append(("base_analitica_final", len(cleaned)))
    write_report(counts)

    print(f"Base original: {len(rows)}")
    print(f"Base analítica final: {len(cleaned)}")
    print(f"Arquivo salvo em: {OUTPUT}")
    print(f"Relatório salvo em: {REPORT}")


if __name__ == "__main__":
    main()
