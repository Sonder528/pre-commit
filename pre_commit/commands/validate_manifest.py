from __future__ import annotations

from collections.abc import Sequence

from pre_commit import clientlib
from pre_commit.errors import AggregateError


def validate_manifest(filenames: Sequence[str]) -> int:
    errors: list[tuple[str, Exception]] = []

    for filename in filenames:
        try:
            clientlib.load_manifest(filename)
        except (clientlib.InvalidManifestError, Exception) as e:
            errors.append((filename, e))

    if not errors:
        return 0

    if len(errors) == 1:
        filename, exc = errors[0]
        print(f'Error in manifest file {filename}:')
        print(exc)
    else:
        agg = AggregateError.from_errors(
            f'Found {len(errors)} manifest file error(s):',
            errors,
        )
        print(agg)

    return 1
