from __future__ import annotations

import os.path

import pytest

from pre_commit import clientlib
from pre_commit.commands.validate_config import validate_config
from pre_commit.commands.validate_manifest import validate_manifest
from pre_commit.errors import AggregateError
from pre_commit.errors import ConfigFileNotFoundError
from pre_commit.errors import FatalError
from pre_commit.errors import InsideGitDirectoryError
from pre_commit.errors import InvalidGitRepositoryError
from pre_commit.errors import ManifestFileNotFoundError
from testing.fixtures import write_config


def test_fatal_error_is_runtime_error():
    assert issubclass(FatalError, RuntimeError)


def test_config_file_not_found_error_is_fatal_error():
    assert issubclass(ConfigFileNotFoundError, FatalError)


def test_manifest_file_not_found_error_is_fatal_error():
    assert issubclass(ManifestFileNotFoundError, FatalError)


def test_invalid_git_repository_error_is_fatal_error():
    assert issubclass(InvalidGitRepositoryError, FatalError)


def test_inside_git_directory_error_is_fatal_error():
    assert issubclass(InsideGitDirectoryError, FatalError)


def test_aggregate_error_is_fatal_error():
    assert issubclass(AggregateError, FatalError)


def test_config_file_not_found_error_message(tmpdir):
    config_file = tmpdir.join('nonexistent.yaml').strpath
    with pytest.raises(ConfigFileNotFoundError) as excinfo:
        clientlib.load_config(config_file)

    error_msg = str(excinfo.value)
    assert 'Config file not found' in error_msg
    assert config_file in error_msg
    assert 'sample-config' in error_msg


def test_manifest_file_not_found_error_message(tmpdir):
    manifest_file = tmpdir.join('nonexistent.yaml').strpath
    with pytest.raises(ManifestFileNotFoundError) as excinfo:
        clientlib.load_manifest(manifest_file)

    error_msg = str(excinfo.value)
    assert 'Manifest file not found' in error_msg
    assert manifest_file in error_msg


def test_load_config_existing_valid_file(in_git_dir):
    config = {
        'repos': [{
            'repo': 'local',
            'hooks': [{
                'id': 'test',
                'name': 'test',
                'entry': 'true',
                'language': 'system',
            }],
        }],
    }
    write_config(str(in_git_dir), config)

    result = clientlib.load_config('.pre-commit-config.yaml')
    assert result is not None
    assert 'repos' in result


def test_aggregate_error_single_error():
    errors = [('file1.yaml', ValueError('error1'))]
    agg = AggregateError.from_errors('Test header', errors)

    assert 'file1.yaml' in str(agg)
    assert 'error1' in str(agg)
    assert agg.errors == errors


def test_aggregate_error_multiple_errors():
    errors = [
        ('file1.yaml', ValueError('error1')),
        ('file2.yaml', ValueError('error2')),
    ]
    agg = AggregateError.from_errors('Test header', errors)

    error_msg = str(agg)
    assert 'Test header' in error_msg
    assert 'file1.yaml' in error_msg
    assert 'error1' in error_msg
    assert 'file2.yaml' in error_msg
    assert 'error2' in error_msg
    assert agg.errors == errors


def test_validate_config_no_files():
    assert validate_config(()) == 0


def test_validate_config_nonexistent_file(tmpdir, capsys):
    with tmpdir.as_cwd():
        result = validate_config(('nonexistent.yaml',))

    assert result == 1
    captured = capsys.readouterr()
    assert 'Error in config file' in captured.out
    assert 'nonexistent.yaml' in captured.out


def test_validate_manifest_nonexistent_file(tmpdir, capsys):
    with tmpdir.as_cwd():
        result = validate_manifest(('nonexistent.yaml',))

    assert result == 1
    captured = capsys.readouterr()
    assert 'Error in manifest file' in captured.out
    assert 'nonexistent.yaml' in captured.out


def test_validate_config_multiple_nonexistent_files(tmpdir, capsys):
    with tmpdir.as_cwd():
        result = validate_config(('file1.yaml', 'file2.yaml'))

    assert result == 1
    captured = capsys.readouterr()
    assert '2 config file error(s)' in captured.out
    assert 'file1.yaml' in captured.out
    assert 'file2.yaml' in captured.out


def test_validate_config_invalid_yaml(tmpdir, capsys):
    invalid_yaml = tmpdir.join('invalid.yaml')
    invalid_yaml.write('{invalid: yaml: content')

    with tmpdir.as_cwd():
        result = validate_config((invalid_yaml.strpath,))

    assert result == 1
    captured = capsys.readouterr()
    assert 'Error in config file' in captured.out


def test_validate_config_valid_file(in_git_dir, capsys):
    config = {
        'repos': [{
            'repo': 'local',
            'hooks': [{
                'id': 'test',
                'name': 'test',
                'entry': 'true',
                'language': 'system',
            }],
        }],
    }
    write_config(str(in_git_dir), config)

    result = validate_config(('.pre-commit-config.yaml',))

    assert result == 0
    captured = capsys.readouterr()
    assert captured.out == ''
