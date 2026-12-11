from pathlib import Path

from constructors import VM


PROGRAM_DIR = Path(__file__).resolve().parent.parent


def load_program(filename: str) -> VM:
    filename = filename.strip()
    if not filename:
        raise ValueError('Enter a program file path.')

    path = Path(filename)
    if path.suffix.lower() != '.blang':
        raise ValueError('Program files must use the .blang extension.')
    if not path.is_absolute():
        path = PROGRAM_DIR / path
    if not path.is_file():
        raise ValueError(f'Program file not found: {filename}')

    try:
        source = path.read_text(encoding='utf-8')
    except (OSError, UnicodeError) as exc:
        raise ValueError(f'Unable to read program file: {filename}') from exc

    return VM(source)


def main():
    while True:
        try:
            filename = input('Program file (.blang), or END to exit: ')
        except EOFError:
            break

        if filename.strip().upper() == 'END':
            break

        try:
            virtual_machine = load_program(filename)
        except ValueError as exc:
            print(f'Invalid program: {exc}')
            continue

        virtual_machine.run()


if __name__ == '__main__':
    main()
