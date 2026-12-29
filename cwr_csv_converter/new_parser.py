import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union


class CWRParseError(Exception):
    """Raised when CWR file parsing fails."""
    pass


class NewCWRParser:
    """
    A new CWR parser to handle the specific format of the example CWR file.
    """

    def __init__(self, validate: bool = True):
        self.validate = validate
        logging.info(f"Initialized NewCWRParser with validation: {validate}")

    def parse_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"CWR file not found: {file_path}")

        if not file_path.is_file():
            raise CWRParseError(f"Path is not a file: {file_path}")

        logging.info(f"Parsing CWR file with NewCWRParser: {file_path}")

        try:
            with open(file_path, 'r', encoding='latin-1') as f:
                lines = f.readlines()

            header = self._parse_header(lines[0])
            groups = self._parse_groups(lines[1:-1])
            trailer = self._parse_trailer(lines[-1])

            return {
                "header": header,
                "groups": groups,
                "trailer": trailer
            }

        except Exception as e:
            error_msg = f"Failed to parse CWR file {file_path}: {str(e)}"
            logging.error(error_msg)
            raise CWRParseError(error_msg) from e

    def _parse_header(self, line: str) -> Dict[str, Any]:
        return {
            "sender_type": line[3:5],
            "sender_id": line[5:14],
            "sender_name": line[14:59].strip(),
            "edi_standard": line[59:64].strip(),
            "creation_date": line[64:72],
            "creation_time": line[72:78],
            "transmission_date": line[78:86],
            "character_set": line[86:101].strip(),
        }

    def _parse_trailer(self, line: str) -> Dict[str, Any]:
        return {
            "group_count": int(line[3:8]),
            "transaction_count": int(line[8:16]),
            "record_count": int(line[16:24]),
        }

    def _parse_groups(self, lines: List[str]) -> List[Dict[str, Any]]:
        groups = []
        current_group = None
        for line in lines:
            record_type = line[:3]
            if record_type == "GRH":
                if current_group:
                    groups.append(current_group)
                current_group = self._parse_group_header(line)
                current_group["transactions"] = []
            elif record_type == "GRT":
                if current_group:
                    groups.append(current_group)
                current_group = None
            elif record_type in ["NWR", "REV"]:
                if current_group:
                    transaction = self._parse_transaction(line)
                    current_group["transactions"].append(transaction)
        if current_group:
            groups.append(current_group)
        return groups

    def _parse_group_header(self, line: str) -> Dict[str, Any]:
        return {
            "transaction_type": line[3:6],
            "group_id": int(line[6:11]),
            "version_number": line[11:16].strip(),
            "batch_request_id": int(line[16:26]),
        }

    def _parse_transaction(self, line: str) -> Dict[str, Any]:
        # NWR/REV columns 80-81 are the title language, before the work number.
        work_number = line[81:95].strip()
        return {
            "transaction_type": line[:3],
            "work_title": line[19:79].strip(),
            "language_code": line[79:81].strip(),
            "work_id": work_number,
            "submitter_work_n": work_number,
            "iswc": line[95:106].strip(),
        }

    def extract_works(self, parsed_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        works = []
        for group in parsed_data.get("groups", []):
            for transaction in group.get("transactions", []):
                works.append(transaction)
        return works

    def get_file_info(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        return parsed_data.get("header", {})
