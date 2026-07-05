"""Minimal PostgreSQL ltree column type (avoids a sqlalchemy-utils dependency)."""

import re

from sqlalchemy.types import UserDefinedType


class LtreeType(UserDefinedType):
    cache_ok = True

    def get_col_spec(self, **kw) -> str:
        return "ltree"

    def bind_processor(self, dialect):
        def process(value):
            return value

        return process

    def result_processor(self, dialect, coltype):
        def process(value):
            return value

        return process


def to_ltree_label(s: str) -> str:
    """ltree labels allow only [A-Za-z0-9_] — slugs use hyphens, so translate."""
    return re.sub(r"[^A-Za-z0-9_]", "_", s)


def lesson_cell_path(track: str, slug: str, cell_key: str) -> str:
    return ".".join(to_ltree_label(p) for p in (track, slug, cell_key))
