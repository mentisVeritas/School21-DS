#!/usr/bin/env python3
"""
Install BeautifulSoup and PyTest via requirements, print and save pip freeze.
Run only inside the project venv (ex00/dsb4). Creates venv archive in ex02.
"""
import os
import subprocess
import sys


def _script_dir():
    return os.path.dirname(os.path.abspath(__file__))


def _expected_venv_path():
    return os.path.join(_script_dir(), '..', 'ex00', 'stockcol')


def check_venv():
    venv = os.environ.get('VIRTUAL_ENV')
    if not venv:
        raise RuntimeError('Not running inside a virtual environment')
    expected = os.path.abspath(_expected_venv_path())
    if os.path.abspath(venv) != expected:
        raise RuntimeError(
            f'Wrong virtual environment. Expected: {expected}, got: {venv}'
        )


def install_libraries():
    install_list = os.path.join(_script_dir(), 'install_list.txt')
    subprocess.run(
        [sys.executable, '-m', 'pip', 'install', '-r', install_list],
        check=True,
        capture_output=True,
    )


def get_installed_packages():
    result = subprocess.run(
        [sys.executable, '-m', 'pip', 'freeze'],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def save_requirements(content):
    path = os.path.join(_script_dir(), 'requirements.txt')
    with open(path, 'w') as f:
        f.write(content)
    return path


def create_venv_archive():
    import tarfile
    venv_path = os.path.abspath(_expected_venv_path())
    if not os.path.isdir(venv_path):
        raise FileNotFoundError(f'Venv not found: {venv_path}')
    archive_path = os.path.join(_script_dir(), 'venv_archive.tar.gz')
    with tarfile.open(archive_path, 'w:gz') as tar:
        tar.add(venv_path, arcname=os.path.basename(venv_path))
    return archive_path


def main():
    check_venv()
    install_libraries()
    packages = get_installed_packages()
    print(packages)
    save_requirements(packages)
    archive_path = create_venv_archive()
    print(f'\nVenv archived to: {archive_path}', file=sys.stderr)


if __name__ == '__main__':
    main()
