"""Recursive descent parser for Android.bp (Blueprint) files.

Blueprint syntax:
  - Modules: module_type { prop: value, ... }
  - Properties: name: value
  - Values: "string", true/false, 123, ["list"], { map }, expr + expr
  - Comments: // line, /* block */
  - Assignments: var = value, var += value
  - Select: select(soong_config_variable("namespace", "var"), { ... })
"""

from __future__ import annotations

from .ast_types import (
    Assignment,
    BoolValue,
    BpFile,
    Comment,
    IdentifierValue,
    IntValue,
    ListValue,
    MapValue,
    Module,
    OperatorValue,
    ParseError,
    Position,
    Property,
    Range,
    StringValue,
    Value,
)

# Token types
TOK_IDENT = "IDENT"
TOK_STRING = "STRING"
TOK_INT = "INT"
TOK_LBRACE = "{"
TOK_RBRACE = "}"
TOK_LBRACKET = "["
TOK_RBRACKET = "]"
TOK_LPAREN = "("
TOK_RPAREN = ")"
TOK_COLON = ":"
TOK_COMMA = ","
TOK_PLUS = "+"
TOK_EQUALS = "="
TOK_PLUSEQ = "+="
TOK_COMMENT = "COMMENT"
TOK_EOF = "EOF"
TOK_NEWLINE = "NEWLINE"


class Token:
    __slots__ = ("type", "value", "pos")

    def __init__(self, type: str, value: str, pos: Position):
        self.type = type
        self.value = value
        self.pos = pos

    def __repr__(self) -> str:
        return f"Token({self.type}, {self.value!r}, {self.pos})"


class Lexer:
    """Tokenizer for Blueprint files."""

    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 0
        self.col = 0

    def _cur_pos(self) -> Position:
        return Position(self.line, self.col)

    def _peek(self) -> str:
        if self.pos >= len(self.source):
            return ""
        return self.source[self.pos]

    def _advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 0
        else:
            self.col += 1
        return ch

    def _skip_whitespace(self):
        while self.pos < len(self.source) and self.source[self.pos] in " \t\r\n":
            self._advance()

    def _read_string(self) -> Token:
        start = self._cur_pos()
        quote = self._advance()  # consume opening quote
        value = []
        while self.pos < len(self.source):
            ch = self._advance()
            if ch == "\\":
                if self.pos < len(self.source):
                    escaped = self._advance()
                    if escaped == "n":
                        value.append("\n")
                    elif escaped == "t":
                        value.append("\t")
                    elif escaped == "\\":
                        value.append("\\")
                    elif escaped == '"':
                        value.append('"')
                    else:
                        value.append("\\" + escaped)
            elif ch == quote:
                return Token(TOK_STRING, "".join(value), start)
            else:
                value.append(ch)
        return Token(TOK_STRING, "".join(value), start)

    def _read_raw_string(self) -> Token:
        """Read backtick-quoted raw string."""
        start = self._cur_pos()
        self._advance()  # consume opening backtick
        value = []
        while self.pos < len(self.source):
            ch = self._advance()
            if ch == "`":
                return Token(TOK_STRING, "".join(value), start)
            value.append(ch)
        return Token(TOK_STRING, "".join(value), start)

    def _read_ident(self) -> Token:
        start = self._cur_pos()
        value = []
        while self.pos < len(self.source) and (
            self.source[self.pos].isalnum() or self.source[self.pos] == "_"
        ):
            value.append(self._advance())
        return Token(TOK_IDENT, "".join(value), start)

    def _read_number(self) -> Token:
        start = self._cur_pos()
        value = []
        while self.pos < len(self.source) and self.source[self.pos].isdigit():
            value.append(self._advance())
        return Token(TOK_INT, "".join(value), start)

    def _read_line_comment(self) -> Token:
        start = self._cur_pos()
        self._advance()  # /
        self._advance()  # /
        value = []
        while self.pos < len(self.source) and self.source[self.pos] != "\n":
            value.append(self._advance())
        return Token(TOK_COMMENT, "".join(value), start)

    def _read_block_comment(self) -> Token:
        start = self._cur_pos()
        self._advance()  # /
        self._advance()  # *
        value = []
        while self.pos < len(self.source):
            if self.source[self.pos] == "*" and self.pos + 1 < len(self.source) and self.source[self.pos + 1] == "/":
                self._advance()  # *
                self._advance()  # /
                return Token(TOK_COMMENT, "".join(value), start)
            value.append(self._advance())
        return Token(TOK_COMMENT, "".join(value), start)

    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []
        while self.pos < len(self.source):
            self._skip_whitespace()
            if self.pos >= len(self.source):
                break

            ch = self._peek()

            if ch == "/" and self.pos + 1 < len(self.source):
                next_ch = self.source[self.pos + 1]
                if next_ch == "/":
                    tokens.append(self._read_line_comment())
                    continue
                elif next_ch == "*":
                    tokens.append(self._read_block_comment())
                    continue

            if ch == '"':
                tokens.append(self._read_string())
            elif ch == "`":
                tokens.append(self._read_raw_string())
            elif ch.isalpha() or ch == "_":
                tokens.append(self._read_ident())
            elif ch.isdigit():
                tokens.append(self._read_number())
            elif ch == "{":
                tokens.append(Token(TOK_LBRACE, ch, self._cur_pos()))
                self._advance()
            elif ch == "}":
                tokens.append(Token(TOK_RBRACE, ch, self._cur_pos()))
                self._advance()
            elif ch == "[":
                tokens.append(Token(TOK_LBRACKET, ch, self._cur_pos()))
                self._advance()
            elif ch == "]":
                tokens.append(Token(TOK_RBRACKET, ch, self._cur_pos()))
                self._advance()
            elif ch == "(":
                tokens.append(Token(TOK_LPAREN, ch, self._cur_pos()))
                self._advance()
            elif ch == ")":
                tokens.append(Token(TOK_RPAREN, ch, self._cur_pos()))
                self._advance()
            elif ch == ":":
                tokens.append(Token(TOK_COLON, ch, self._cur_pos()))
                self._advance()
            elif ch == ",":
                tokens.append(Token(TOK_COMMA, ch, self._cur_pos()))
                self._advance()
            elif ch == "+" and self.pos + 1 < len(self.source) and self.source[self.pos + 1] == "=":
                pos = self._cur_pos()
                self._advance()
                self._advance()
                tokens.append(Token(TOK_PLUSEQ, "+=", pos))
            elif ch == "+":
                tokens.append(Token(TOK_PLUS, ch, self._cur_pos()))
                self._advance()
            elif ch == "=":
                tokens.append(Token(TOK_EQUALS, ch, self._cur_pos()))
                self._advance()
            else:
                self._advance()

        tokens.append(Token(TOK_EOF, "", self._cur_pos()))
        return tokens


class Parser:
    """Recursive descent parser for Blueprint files."""

    def __init__(self, source: str, path: str = ""):
        self.source = source
        self.path = path
        self.tokens: list[Token] = []
        self.pos = 0
        self.comments: list[Comment] = []
        self.errors: list[ParseError] = []

    def _cur(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]  # EOF

    def _peek_type(self) -> str:
        return self._cur().type

    def _advance(self) -> Token:
        tok = self._cur()
        self.pos += 1
        return tok

    def _expect(self, tok_type: str) -> Token | None:
        if self._peek_type() == tok_type:
            return self._advance()
        tok = self._cur()
        self.errors.append(ParseError(
            f"Expected {tok_type}, got {tok.type} ({tok.value!r})",
            Range(tok.pos, Position(tok.pos.line, tok.pos.col + max(len(tok.value), 1))),
        ))
        return None

    def _skip_comments(self) -> Comment | None:
        """Skip comment tokens, collecting them. Return last comment (for doc attachment)."""
        last = None
        while self._peek_type() == TOK_COMMENT:
            tok = self._advance()
            c = Comment(
                text=tok.value.strip(),
                range=Range(tok.pos, Position(tok.pos.line, tok.pos.col + len(tok.value) + 2)),
                is_line=not tok.value.startswith("*"),
            )
            self.comments.append(c)
            last = c
        return last

    def parse(self) -> BpFile:
        lexer = Lexer(self.source)
        self.tokens = [t for t in lexer.tokenize()]
        self.pos = 0

        bp_file = BpFile(path=self.path)

        while self._peek_type() != TOK_EOF:
            self._skip_comments()
            if self._peek_type() == TOK_EOF:
                break

            if self._peek_type() == TOK_IDENT:
                # Could be module definition or assignment
                # Peek ahead to determine
                ident_tok = self._cur()

                # Look ahead past the identifier
                save_pos = self.pos
                self._advance()
                self._skip_comments()
                next_type = self._peek_type()
                self.pos = save_pos  # restore

                if next_type == TOK_LBRACE:
                    module = self._parse_module()
                    if module:
                        bp_file.modules.append(module)
                elif next_type in (TOK_EQUALS, TOK_PLUSEQ):
                    assign = self._parse_assignment()
                    if assign:
                        bp_file.assignments.append(assign)
                else:
                    # Skip unknown token
                    self._advance()
            else:
                self._advance()

        bp_file.comments = self.comments
        bp_file.errors = self.errors
        return bp_file

    def _parse_module(self) -> Module | None:
        comment = self._skip_comments()
        type_tok = self._expect(TOK_IDENT)
        if not type_tok:
            return None

        type_range = Range(type_tok.pos, Position(type_tok.pos.line, type_tok.pos.col + len(type_tok.value)))

        self._skip_comments()
        if not self._expect(TOK_LBRACE):
            return Module(type=type_tok.value, type_range=type_range, range=Range(type_tok.pos, type_tok.pos))

        properties = self._parse_properties()

        end_tok = self._cur()
        self._expect(TOK_RBRACE)

        return Module(
            type=type_tok.value,
            properties=properties,
            type_range=type_range,
            range=Range(type_tok.pos, Position(end_tok.pos.line, end_tok.pos.col + 1)),
            comment=comment,
        )

    def _parse_properties(self) -> list[Property]:
        props: list[Property] = []
        while self._peek_type() not in (TOK_RBRACE, TOK_EOF):
            comment = self._skip_comments()
            if self._peek_type() in (TOK_RBRACE, TOK_EOF):
                break

            prop = self._parse_property()
            if prop:
                if comment and not prop.comment:
                    prop.comment = comment
                props.append(prop)

            # Optional trailing comma
            self._skip_comments()
            if self._peek_type() == TOK_COMMA:
                self._advance()
        return props

    def _parse_property(self) -> Property | None:
        name_tok = self._expect(TOK_IDENT)
        if not name_tok:
            self._advance()  # skip to recover
            return None

        name_range = Range(name_tok.pos, Position(name_tok.pos.line, name_tok.pos.col + len(name_tok.value)))

        self._skip_comments()
        if not self._expect(TOK_COLON):
            return Property(name=name_tok.value, name_range=name_range)

        self._skip_comments()
        value = self._parse_value()

        end = value.range.end if value and value.range else name_range.end

        return Property(
            name=name_tok.value,
            value=value,
            name_range=name_range,
            range=Range(name_tok.pos, end),
        )

    def _parse_value(self) -> Value | None:
        self._skip_comments()
        tok_type = self._peek_type()

        if tok_type == TOK_STRING:
            value = self._parse_string()
        elif tok_type == TOK_INT:
            value = self._parse_int()
        elif tok_type == TOK_IDENT:
            value = self._parse_ident_or_bool()
        elif tok_type == TOK_LBRACKET:
            value = self._parse_list()
        elif tok_type == TOK_LBRACE:
            value = self._parse_map()
        else:
            tok = self._cur()
            self.errors.append(ParseError(
                f"Unexpected token {tok.type} ({tok.value!r})",
                Range(tok.pos, Position(tok.pos.line, tok.pos.col + max(len(tok.value), 1))),
            ))
            self._advance()
            return None

        # Check for + operator (concatenation)
        self._skip_comments()
        if self._peek_type() == TOK_PLUS:
            plus_tok = self._advance()
            self._skip_comments()
            right = self._parse_value()
            end = right.range.end if right and right.range else plus_tok.pos
            value = OperatorValue(
                op="+",
                left=value,
                right=right,
                range=Range(value.range.start if value and value.range else plus_tok.pos, end),
            )

        return value

    def _parse_string(self) -> StringValue:
        tok = self._advance()
        return StringValue(
            value=tok.value,
            range=Range(tok.pos, Position(tok.pos.line, tok.pos.col + len(tok.value) + 2)),
        )

    def _parse_int(self) -> IntValue:
        tok = self._advance()
        return IntValue(
            value=int(tok.value),
            range=Range(tok.pos, Position(tok.pos.line, tok.pos.col + len(tok.value))),
        )

    def _parse_ident_or_bool(self) -> Value:
        tok = self._advance()
        r = Range(tok.pos, Position(tok.pos.line, tok.pos.col + len(tok.value)))

        if tok.value == "true":
            return BoolValue(value=True, range=r)
        elif tok.value == "false":
            return BoolValue(value=False, range=r)
        elif tok.value == "select":
            return self._parse_select(tok)
        else:
            return IdentifierValue(name=tok.value, range=r)

    def _parse_select(self, select_tok: Token) -> Value:
        """Parse select() expressions — we skip the internals for now."""
        start = select_tok.pos
        if self._peek_type() != TOK_LPAREN:
            return IdentifierValue(name="select", range=Range(start, Position(start.line, start.col + 6)))

        depth = 0
        while self._peek_type() != TOK_EOF:
            if self._peek_type() == TOK_LPAREN:
                depth += 1
                self._advance()
            elif self._peek_type() == TOK_RPAREN:
                depth -= 1
                end_tok = self._advance()
                if depth == 0:
                    return IdentifierValue(
                        name="select(...)",
                        range=Range(start, Position(end_tok.pos.line, end_tok.pos.col + 1)),
                    )
            else:
                self._advance()

        return IdentifierValue(name="select", range=Range(start, self._cur().pos))

    def _parse_list(self) -> ListValue:
        start_tok = self._advance()  # [
        items: list[Value] = []

        while self._peek_type() not in (TOK_RBRACKET, TOK_EOF):
            self._skip_comments()
            if self._peek_type() == TOK_RBRACKET:
                break

            value = self._parse_value()
            if value:
                items.append(value)

            self._skip_comments()
            if self._peek_type() == TOK_COMMA:
                self._advance()

        end_tok = self._cur()
        self._expect(TOK_RBRACKET)

        return ListValue(
            items=items,
            range=Range(start_tok.pos, Position(end_tok.pos.line, end_tok.pos.col + 1)),
        )

    def _parse_map(self) -> MapValue:
        start_tok = self._advance()  # {
        properties = self._parse_properties()

        end_tok = self._cur()
        self._expect(TOK_RBRACE)

        return MapValue(
            properties=properties,
            range=Range(start_tok.pos, Position(end_tok.pos.line, end_tok.pos.col + 1)),
        )

    def _parse_assignment(self) -> Assignment | None:
        name_tok = self._expect(TOK_IDENT)
        if not name_tok:
            return None

        name_range = Range(name_tok.pos, Position(name_tok.pos.line, name_tok.pos.col + len(name_tok.value)))

        self._skip_comments()
        is_append = False
        if self._peek_type() == TOK_PLUSEQ:
            is_append = True
            self._advance()
        elif self._peek_type() == TOK_EQUALS:
            self._advance()
        else:
            return None

        self._skip_comments()
        value = self._parse_value()
        end = value.range.end if value and value.range else name_range.end

        return Assignment(
            name=name_tok.value,
            value=value,
            is_append=is_append,
            name_range=name_range,
            range=Range(name_tok.pos, end),
        )


def parse_bp(source: str, path: str = "") -> BpFile:
    """Parse an Android.bp source string into a BpFile AST."""
    return Parser(source, path).parse()
