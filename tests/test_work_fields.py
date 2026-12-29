import csv

import pytest

from cwr_csv_converter.converter import CWRConverter


@pytest.mark.parametrize("record", ["NWR", "REV"])
@pytest.mark.parametrize("language", ["EN", "  "])
def test_flat_work_identifiers(tmp_path, record, language):
    source = tmp_path / "registration.cwr"
    work_number = "00012345678901"
    iswc = "T1234567894"
    source.write_text(
        "HDRPB000000001" + "Example".ljust(45) + "01.102026010112000020260101\n"
        f"GRH{record}0000102.200000000001\n"
        f"{record}0000000000000000{'Example':60}{language}{work_number}{iswc}\n"
        "GRT000010000000100000003\n"
        "TRL000010000000100000005\n",
        encoding="latin-1",
    )

    output, = CWRConverter().convert_file(source, tmp_path, include_metadata=False)
    with output.open(newline="", encoding="utf-8") as stream:
        row, = csv.DictReader(stream)

    assert row["work_id"] == work_number
    assert row["submitter_work_n"] == work_number
    assert row["language_code"] == language.strip()
    assert row["iswc"] == iswc

