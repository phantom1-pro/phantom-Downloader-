from pathlib import Path


def test_application_entrypoint_exists():
    assert Path("src/phantom_downloader/main.py").is_file()
