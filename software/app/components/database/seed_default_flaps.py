#!/usr/bin/env python3

import os
import sys
from typing import List, Tuple
import logging
import requests
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
print(sys.path)
from app.components.database.split_flap_database import SplitFlapDatabase
import utils

WHITE = "#FFFFFF"

DEFAULT_FLAPS: List[Tuple[str, str]] = [
    ("BLANK", " "),
    ("A", "A"),
    ("B", "B"),
    ("C", "C"),
    ("D", "D"),
    ("E", "E"),
    ("F", "F"),
    ("G", "G"),
    ("H", "H"),
    ("I", "I"),
    ("J", "J"),
    ("K", "K"),
    ("L", "L"),
    ("M", "M"),
    ("N", "N"),
    ("O", "O"),
    ("P", "P"),
    ("Q", "Q"),
    ("R", "R"),
    ("S", "S"),
    ("T", "T"),
    ("U", "U"),
    ("V", "V"),
    ("W", "W"),
    ("X", "X"),
    ("Y", "Y"),
    ("Z", "Z"),
    ("ZERO", "0"),
    ("ONE", "1"),
    ("TWO", "2"),
    ("THREE", "3"),
    ("FOUR", "4"),
    ("FIVE", "5"),
    ("SIX", "6"),
    ("SEVEN", "7"),
    ("EIGHT", "8"),
    ("NINE", "9"),
    ("QUESTION_MARK", "?"),
    ("EXCLAIMATION", "!"),
    ("AT", "@"),
    ("POUND", "#"),
    ("DOLLAR", "$"),
    ("AMPERSAND", "&"),
    ("LEFT_PAREN", "["),
    ("RIGHT_PAREN", "]"),
    ("HYPHEN", "-"),
    ("PLUS", "+"),
    ("EQUALS", "="),
    ("COLON", ":"),
    ("PERCENT", "%"),
    ("APOSTRAPHE", "'"),
    ("MESSAGE", "✉"),
    ("STAR", "★"),
    ("SUN", "☀"),
    ("UP", "↑"),
    ("DOWN", "↓"),
    ("DEGREE", "°"),
    ("SMILEY", "☺"),
    ("SMILEY_FILLED", "☻"),
    ("HEART", "♥"),
    ("MUSIC", "♫"),
    ("UMBRELLA", "☂"),
    ("LIGHTNING", "⚡︎"),
    ("WHITE", "■"),
]


def seed_default() -> int:

    logger = logging.getLogger("DatabaseStartup")
    NUM_FLAPS = int(utils.get_env_var("DISP_NUM_FLAPS"))
    DB_PATH = utils.get_env_var("DISP_DB")

    utils.create_logger()

    logger.info(f"Creating {len(DEFAULT_FLAPS)} default flap definitions in {DB_PATH}")
    database = SplitFlapDatabase(database_file=DB_PATH, num_flaps=NUM_FLAPS)
    if database.flap_positions_initialized():
        logger.info("Flap table already initialized, exiting...")
        return 

    if len(DEFAULT_FLAPS) != NUM_FLAPS:
        raise ValueError(f"Expected {NUM_FLAPS} default flap definitions, got {len(DEFAULT_FLAPS)}")
    
    with database.connect() as db:
        for position, (key, glyph) in enumerate(DEFAULT_FLAPS):
            payload = {
                "position": position,
                "key": key,
                "glyph": glyph,
                "color_hex": WHITE,
            }
            try:
                logger.info(f"Adding {key} to {position}")
                db.add_flap(**payload)
            except Exception as exc:
                logger.error(f"Error at position {position}: {exc}")
                return 1

    logger.info("All default flaps sent successfully.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        logger.warning("\nInterrupted by user")
        raise SystemExit(130)
