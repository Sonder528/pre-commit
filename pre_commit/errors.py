from __future__ import annotations

import os.path
from typing import Any


class FatalError(RuntimeError):
    pass


class ConfigFileNotFoundError(FatalError):
    def __init__(self, config_file: str) -> None:
        self.config_file = config_file
        abs_path = os.path.abspath(config_file)
        super().__init__(
            f'Config file not found: {abs_path}\n'
            f'Hint: Make sure you are in the correct directory or use '
            f'`--config` to specify an alternate path.\n'
            f'To create a sample config file, run: `pre-commit sample-config`'
        )


class ManifestFileNotFoundError(FatalError):
    def __init__(self, manifest_file: str) -> None:
        self.manifest_file = manifest_file
        abs_path = os.path.abspath(manifest_file)
        super().__init__(
            f'Manifest file not found: {abs_path}'
        )


class InvalidGitRepositoryError(FatalError):
    def __init__(self, path: str) -> None:
        self.path = path
        abs_path = os.path.abspath(path)
        super().__init__(
            f'Not a git repository (or any of the parent directories): {abs_path}\n'
            f'Hint: Run `git init` to initialize a git repository, or '
            f'change to a directory that is already a git repository.'
        )


class InsideGitDirectoryError(FatalError):
    def __init__(self, git_dir: str) -> None:
        self.git_dir = git_dir
        super().__init__(
            f'Cannot operate inside the .git directory: {git_dir}\n'
            f'Hint: Change to the working tree directory instead of the .git directory.'
        )


class AggregateError(FatalError):
    def __init__(self, message: str, errors: list[Any]) -> None:
        self.errors = errors
        super().__init__(message)

    @classmethod
    def from_errors(
            cls,
            header: str,
            errors: list[tuple[str, Exception]],
    ) -> 'AggregateError':
        if len(errors) == 1:
            filename, exc = errors[0]
            return cls(f'Error in {filename}:\n{exc}', errors)

        lines = [header, '']
        for i, (filename, exc) in enumerate(errors, 1):
            lines.append(f'{i}. {filename}:')
            for line in str(exc).splitlines():
                lines.append(f'   {line}')
            if i < len(errors):
                lines.append('')

        return cls('\n'.join(lines), errors)
