       #!/usr/bin/env python3
"""
Hack assembler (capstone Part B).  Personal number K = 59.

K mod 3 = 2  ->  extra feature: print a WARNING if the same label is
written twice, e.g. "Line 12: warning: label 'LOOP' already defined at
instruction 4 (keeping the first one)".

Usage:  python assembler.py Prog.asm      ->  writes Prog.hack
"""
import sys

# ---------------------------------------------------------------- tables
# comp field = a-bit followed by c1..c6 (7 bits total). a=1 means "use M".
COMP = {
    '0': '0101010', '1': '0111111', '-1': '0111010',
    'D': '0001100', 'A': '0110000', '!D': '0001101', '!A': '0110001',
    '-D': '0001111', '-A': '0110011', 'D+1': '0011111', 'A+1': '0110111',
    'D-1': '0001110', 'A-1': '0110010', 'D+A': '0000010', 'D-A': '0010011',
    'A-D': '0000111', 'D&A': '0000000', 'D|A': '0010101',
    'M': '1110000', '!M': '1110001', '-M': '1110011', 'M+1': '1110111',
    'M-1': '1110010', 'D+M': '1000010', 'D-M': '1010011', 'M-D': '1000111',
    'D&M': '1000000', 'D|M': '1010101',
}
JUMP = {
    '': '000', 'JGT': '001', 'JEQ': '010', 'JGE': '011',
    'JLT': '100', 'JNE': '101', 'JLE': '110', 'JMP': '111',
}
# symbols that exist before we read any file
PREDEFINED = {
    'SP': 0, 'LCL': 1, 'ARG': 2, 'THIS': 3, 'THAT': 4,
    'SCREEN': 16384, 'KBD': 24576,
}
for i in range(16):
    PREDEFINED['R%d' % i] = i


class AsmError(Exception):
    """A mistake in the .asm file. Carries the source line number."""
    def __init__(self, line_no, message):
        Exception.__init__(self, "Line %d: %s" % (line_no, message))


# ---------------------------------------------------------------- helpers
def clean(line):
    """Remove the // comment and all spaces/tabs from one line."""
    return ''.join(line.split('//')[0].split())


def encode_c(text, line_no):
    """Turn  dest=comp;jump  into 16 bits."""
    dest, comp, jump = '', text, ''
    if '=' in comp:
        dest, comp = comp.split('=', 1)
    if ';' in comp:
        comp, jump = comp.split(';', 1)

    if comp not in COMP:
        # allow commutative order, e.g. A+D instead of D+A
        for op in '+&|':
            if op in comp:
                left, right = comp.split(op, 1)
                if right + op + left in COMP:
                    comp = right + op + left
        if comp not in COMP:
            raise AsmError(line_no, "invalid instruction '%s'" % text)
    if jump not in JUMP:
        raise AsmError(line_no, "invalid jump '%s' in '%s'" % (jump, text))
    if any(ch not in 'ADM' for ch in dest) or len(set(dest)) != len(dest):
        raise AsmError(line_no, "invalid destination '%s'" % dest)

    d1 = '1' if 'A' in dest else '0'
    d2 = '1' if 'D' in dest else '0'
    d3 = '1' if 'M' in dest else '0'
    return '111' + COMP[comp] + d1 + d2 + d3 + JUMP[jump]


# ---------------------------------------------------------------- passes
def first_pass(lines):
    """
    Read 1: drop comments/blank lines and record where each (LABEL) is.
    Returns (instructions, symbols).
    instructions = list of (source_line_number, text)
    """
    symbols = dict(PREDEFINED)
    label_line = {}          # label -> source line where first defined
    instructions = []
    for line_no, raw in enumerate(lines, start=1):
        text = clean(raw)
        if not text:
            continue
        if text.startswith('('):
            if not text.endswith(')') or len(text) < 3:
                raise AsmError(line_no, "bad label '%s'" % text)
            name = text[1:-1]
            if name in label_line:
                # ---- extra feature for K mod 3 == 2 ----
                print("Line %d: warning: label '%s' already defined on "
                      "line %d (keeping the first one)"
                      % (line_no, name, label_line[name]))
            else:
                label_line[name] = line_no
                # a label points at the NEXT real instruction
                symbols[name] = len(instructions)
        else:
            instructions.append((line_no, text))
    return instructions, symbols


def second_pass(instructions, symbols):
    """Read 2: turn every instruction into a 16-bit string."""
    out = []
    next_var = 16                       # new variables start at RAM 16
    for line_no, text in instructions:
        if text.startswith('@'):
            sym = text[1:]
            if not sym:
                raise AsmError(line_no, "empty @ instruction")
            if sym.isdigit():
                value = int(sym)
            else:
                if sym not in symbols:  # first time we see this variable
                    symbols[sym] = next_var
                    next_var += 1
                value = symbols[sym]
            if value > 32767:
                raise AsmError(line_no, "address %d too large" % value)
            out.append(format(value, '016b'))
        else:
            out.append(encode_c(text, line_no))
    return out


def assemble(lines):
    instructions, symbols = first_pass(lines)
    return second_pass(instructions, symbols)


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith('.asm'):
        print("Usage: python assembler.py Prog.asm")
        sys.exit(1)
    src = sys.argv[1]
    dst = src[:-4] + '.hack'
    try:
        with open(src) as f:
            code = assemble(f.read().splitlines())
    except AsmError as e:
        print("Error:", e)
        sys.exit(1)
    except IOError as e:
        print("Error:", e)
        sys.exit(1)
    with open(dst, 'w') as f:
        f.write('\n'.join(code) + '\n')
    print("Wrote %s (%d instructions)" % (dst, len(code)))


if __name__ == '__main__':
    main()
