import logging
from typing import Any, Dict, List, Optional, Tuple, Union

from control.source.display_controller import DisplayInfo
from app.components.database.split_flap_database import SplitFlapDatabase
from utils import Range, get_database_path

class DisplayRenderError(Exception):
    def __init__(self, error: str) -> None:
        super().__init__(error)


class DisplayHelper:

    def __init__(
        self,
        display_info: DisplayInfo,
        default_flap_position: int = 0,
        default_flap_key: str = "BLANK"
    ) -> None:
        self.logger = logging.getLogger(self.__class__.__name__)
        self._info = display_info
        self._default_position = default_flap_position
        self._default_key = default_flap_key
        self._db = SplitFlapDatabase(
            database_file=get_database_path(),
            num_flaps=display_info.num_flaps
        )
        
    def default_fill(
        self,
        fill_value: Optional[Union[int, str]] = None,
        incoming_values: Optional[Dict[Tuple[int, int], Union[int, str]]] = None,
    ) -> Dict[Tuple[int, int], Union[int, str]]:
        as_position = isinstance(fill_value, int)
        resolve_as = "position" if as_position else "key"
        self.logger.info(f'Default filling with {resolve_as}')
        
        if as_position:
            value = self._default_position
        else:
            value = self._default_key
        if fill_value is not None:
            value = fill_value

        output = self._default_fill(
            skip_values=list(incoming_values.keys()) if incoming_values else None,
            rows=self._info.row_range,
            columns=self._info.column_range,
            value=value
        )
        output.update(incoming_values)
        return output

    def default_fill_position(self) -> Dict[Tuple[int, int], int]:
        return self.default_fill(self._default_position)

    def default_fill_value(self) -> Dict[Tuple[int, int], str]:
        return self.default_fill(self._default_key)

    def center_row(self, text: str, row_value: int, fill_value: str = "BLANK") -> Dict[Tuple[int, int], str]:
        if not isinstance(text, str):
            raise TypeError(f"Expected text to be str, got {type(text).__name__}")

        incoming_size = len(text)
        if incoming_size > self._info.columns:
            raise DisplayRenderError(f"Unable to render text of length {incoming_size}. Display width is {self._info.columns}")

        if row_value < 1 or row_value > self._info.rows:
            raise DisplayRenderError(f"Invalid Row {row_value}, Pick 1-{self._info.rows}")

        start_position = (self._info.columns - incoming_size) // 2 + 1

        output = {}
        for n, char in enumerate(text):
            output[(row_value, n + start_position)] = char

        infill = self._default_fill(
            value=fill_value,
            skip_values=list(output.keys()),
            rows=Range(row_value, row_value),
            columns=self._info.column_range
        )
        output.update(infill)

        return output

    def split_and_center(
        self,
        text: str,
        num_rows: int,
        split_char: str = " ",
        start_row: int = 1,
        fill_value: str = "BLANK"
    ) -> Dict[Tuple[int, int], str]:
        chunks = [chunk for chunk in text.split(split_char) if chunk]
        if not chunks:
            return {}

        lines: List[str] = []
        current_line = ""
        for chunk in chunks:
            if not chunk:
                continue
            
            if len(chunk) > self._info.columns:
                raise DisplayRenderError(f"{chunk} too large to fit on single line ({len(chunk)} > {self._info.columns})")
            
            candidate = chunk + split_char
            if len((current_line + candidate).strip()) <= self._info.columns:
                current_line += candidate 
            else:
                line = current_line.strip()
                if split_char != " ":
                    line = line.removesuffix(split_char).rstrip()
                lines.append(line)
                current_line = candidate

        if current_line:
            line = current_line.strip()
            if split_char != " ":
                line = line.removesuffix(split_char).rstrip()
            lines.append(line)

        if len(lines) > num_rows:
            raise DisplayRenderError(f"Unable to render text on {num_rows}, {len(lines)} lines required")
        
        return self.center_rows(lines, start_row=start_row, fill_value=fill_value)

    def center_rows(self, rows: List[str], fill_value: str = "BLANK", start_row: int = 1) -> Dict[Tuple[int, int], str]:
        if not isinstance(rows, list):
            raise TypeError(f"Expected rows to be list, got {type(rows).__name__}")
        if start_row + len(rows) - 1 > self._info.rows:
            raise DisplayRenderError(f"Too many rows passed in to render. {len(rows) + start_row - 1} requested, only {self._info.rows} available.")

        output: Dict[Tuple[int, int], str] = {}
        for row_offset, text in enumerate(rows):
            output.update(self.center_row(text, row_offset + start_row, fill_value))
        return output

    def center_text(self, text: str) -> Dict[Tuple[int, int], str]:
        if text is None:
            return {}
        if not isinstance(text, str):
            raise TypeError(f"Expected text to be str, got {type(text).__name__}")

        normalized = text.replace("\r\n", "\n").replace("\r", "\n")
        lines = normalized.split("\n") if normalized else [""]
        output: Dict[Tuple[int, int], str] = {}

        start_row = max(1, (self._info.rows - len(lines)) // 2 + 1)

        for row_offset, line in enumerate(lines):
            row = start_row + row_offset
            if row > self._info.rows:
                break

            visible_line = line[: self._info.columns]
            if not visible_line:
                continue

            start_col = max(1, (self._info.columns - len(visible_line)) // 2 + 1)
            for col_offset, character in enumerate(visible_line):
                output[(row, start_col + col_offset)] = character

        return output

    def glyph_lookup(self, key: str) -> str:
        with self._db.connect() as db:
            flap = db.get_flap_data_by_key(key)
        return flap.glyph

    def _default_fill(self, value: Any, rows: Range, columns: Range, skip_values: Optional[List[Tuple[int, int]]] = None) -> Dict[Tuple[int, int], Any]:
        if skip_values is None:
            skip_values = []

        output = {}
        for row in rows:
            for column in columns:
                location = (row, column)
                if location in skip_values:
                    continue
                output[(row, column)] = value
        return output

    @property
    def available_flap_keys(self) -> List[str]:
        with self._db.connect() as db:
            output = [i.key for i in db.get_flaps().flaps.values()]
        return output