#!/usr/bin/env python3
import json, sys, pathlib
from jsonschema import validate, Draft202012Validator
def load_json(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)
def main():
    repo = pathlib.Path(__file__).resolve().parents[1]
    dna = repo / "dna" / "sols_dna_v0_1.json"
    schema = repo / "dna" / "schemas" / "sols_dna_schema_v0_1.json"
    data = load_json(dna)
    sch = load_json(schema)
    Draft202012Validator.check_schema(sch)
    validate(instance=data, schema=sch)
    print("OK: DNA entspricht dem Schema.")
if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"VALIDATION ERROR: {e}")
        sys.exit(1)
