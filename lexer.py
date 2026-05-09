import re
from collections import Counter

# CONFIG
C_KEYWORDS = {'int','float','char','if','else','return','while','for','void'}
C_FUNCTIONS = {'printf','scanf'}
VALID_LIBRARIES = {'stdio.h','stdlib.h','math.h','string.h'}

TOKEN_TYPES = [
    ('PREPROCESSOR', r'#\s*include'),
    ('HEADER', r'<[a-zA-Z0-9_.]+>'),
    ('KEYWORD', r'\b(int|float|char|if|else|return|while|for|void)\b'),
    ('NUMBER', r'\b\d+(\.\d+)?\b'),
    ('STRING', r'"([^"\\]|\\.)*"'),
    ('OPERATOR', r'\+\+|--|&&|\|\||==|!=|>=|<=|[+\-*/=><]'),
    ('SYMBOL', r'[{}();,]'),
    ('IDENTIFIER', r'\b[a-zA-Z_][a-zA-Z0-9_]*\b'),
    ('WHITESPACE', r'\s+'),
]

# LEXER
def lexer(code):
    tokens = []
    errors = []
    symbol_table = {}

    line_no = 1
    column = 1
    current_type = None

    while code:
        match = None

        for token_type, pattern in TOKEN_TYPES:
            regex = re.compile(pattern)
            match = regex.match(code)

            if match:
                value = match.group(0)

                if token_type == 'WHITESPACE':
                    line_breaks = value.count('\n')
                    if line_breaks > 0:
                        line_no += line_breaks
                        column = 1
                    else:
                        column += len(value)

                else:
                    tokens.append((line_no, column, token_type, value))

                    # HEADER CHECK
                    if token_type == 'HEADER':
                        lib = value.strip('<>')
                        if lib not in VALID_LIBRARIES:
                            errors.append(f"Invalid library '{lib}' at line {line_no}")

                    # TYPE TRACKING
                    if token_type == 'KEYWORD' and value in ['int','float','char']:
                        current_type = value

                    # IDENTIFIER HANDLING
                    if token_type == 'IDENTIFIER':

                        # FUNCTION HANDLING
                        if code[len(value):].startswith("("):

                            # Function definition (int main())
                            if current_type is not None:
                                symbol_table[value] = {
                                    "type": f"function returning {current_type}",
                                    "line": line_no
                                }

                            # Built-in functions
                            elif value not in C_FUNCTIONS:
                                errors.append(f"Invalid function '{value}' at line {line_no}")

                        else:
                            # Variable handling
                            if value not in symbol_table:
                                symbol_table[value] = {
                                    "type": current_type,
                                    "line": line_no
                                }

                    # Reset type after declaration
                    if token_type == 'SYMBOL' and value == ';':
                        current_type = None

                    column += len(value)

                code = code[len(value):]
                break

        # INVALID TOKEN
        if not match:
            errors.append(f"Invalid token '{code[0]}' at line {line_no}, column {column}")
            tokens.append((line_no, column, 'ERROR', code[0]))
            code = code[1:]
            column += 1

    return tokens, symbol_table, errors


# SYNTAX CHECKS
def check_syntax(code):
    errors = []
    lines = code.split('\n')

    for i, line in enumerate(lines, start=1):
        line = line.strip()

        if not line:
            continue

        if (not line.endswith(';') and
            not line.endswith('{') and
            not line.endswith('}') and
            not line.startswith('#') and
            not line.startswith('if') and
            not line.startswith('while') and
            not line.startswith('for')):

            errors.append(f"Possible missing ';' at line {i}")

    # Bracket matching
    stack = []
    for ch in code:
        if ch == '{':
            stack.append('{')
        elif ch == '}':
            if not stack:
                errors.append("Unmatched '}' found")
            else:
                stack.pop()

    if stack:
        errors.append("Missing '}'")

    return errors


# SEMANTIC CHECKS
def semantic_checks(tokens):
    errors = []

    for i in range(len(tokens)):
        line, col, ttype, value = tokens[i]

        if value == '/':
            if i+1 < len(tokens) and tokens[i+1][3] == '0':
                errors.append(f"Division by zero at line {line}")

    return errors