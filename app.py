from flask import Flask, request, jsonify
from flask_cors import CORS
from lexer import lexer, check_syntax, semantic_checks
import re

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return "Mini Compiler API is running 🚀"

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    code = data.get("code", "")

    # Remove comments
    code = re.sub(r'//.*|/\*[\s\S]*?\*/', '', code)

    tokens, symbol_table, lex_errors = lexer(code)
    syntax_errors = check_syntax(code)
    semantic_errors = semantic_checks(tokens)

    return jsonify({
        "tokens": tokens,
        "symbol_table": symbol_table,
        "errors": lex_errors + syntax_errors + semantic_errors
    })

if __name__ == "__main__":
    app.run(debug=True)