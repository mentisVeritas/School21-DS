import sys


def has_cyrillic(s):
    for c in s:
        if '\u0400' <= c <= '\u04FF':
            return True
    return False


def caesar_encode(text, shift):
    result = []
    for c in text:
        if 'a' <= c <= 'z':
            result.append(chr((ord(c) - ord('a') + shift) % 26 + ord('a')))
        elif 'A' <= c <= 'Z':
            result.append(chr((ord(c) - ord('A') + shift) % 26 + ord('A')))
        else:
            result.append(c)
    return ''.join(result)


def caesar_decode(text, shift):
    return caesar_encode(text, -shift)


def caesar():
    args = sys.argv
    if len(args) != 4:
        raise Exception('Incorrect number of arguments')
    mode = args[1]
    text = args[2]
    try:
        shift = int(args[3])
    except ValueError:
        raise Exception('Shift must be an integer')
    if has_cyrillic(text):
        raise Exception('The script does not support your language yet.')
    if mode == 'encode':
        print(caesar_encode(text, shift))
    elif mode == 'decode':
        print(caesar_decode(text, shift))
    else:
        raise Exception('Mode must be encode or decode')


if __name__ == '__main__':
    caesar()
