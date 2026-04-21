from platform import node

from lexer import TokenType, lex, Token
from dataclasses import dataclass
from typing import Optional


@dataclass
class ASTNode:
    verb:      str
    extension: Optional[str] = None
    pattern:   Optional[str] = None
    path:      str           = "."
    days:      Optional[int] = None
    recursive: bool          = False
    force:     bool          = False
    destination: Optional[str] = None 
    is_folder:   bool          = False   



class Parser:
    def __init__(self, tokens: list):
        self.tokens = tokens
        self.pos    = 0

    def peek(self) -> Optional[Token]:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected_type=None) -> Optional[Token]:
        tok = self.peek()
        if tok and (expected_type is None or tok.type == expected_type):
            self.pos += 1
            return tok
        return None

    def parse(self) -> ASTNode:
        return self.parse_command()

    def parse_command(self) -> ASTNode:
        verb_tok = self.consume(TokenType.VERB)
        if not verb_tok:
            raise SyntaxError(
                f"Expected a verb (list, find, search, delete, copy...) "
                f"but got: {[str(t) for t in self.tokens]}"
            )
        node = ASTNode(verb=verb_tok.value)
        self.parse_target(node)
        self.parse_modifiers(node)
        return node

    def parse_target(self, node: ASTNode):
        tok = self.peek()
        if not tok:
            return
        if tok.type == TokenType.FOLDER_MARKER:
            self.consume()              # consume "folder"
            node.is_folder = True
            # next token is the actual folder name
            name_tok = self.peek()
            if name_tok:
                node.pattern = self.consume().value
        elif tok.type == TokenType.EXTENSION:
            node.extension = self.consume().value
        elif tok.type == TokenType.PATTERN:
            node.pattern = self.consume().value
        elif tok.type == TokenType.PATH:
            node.path = self.consume().value

    def parse_modifiers(self, node: ASTNode):
        while self.peek():
            tok = self.peek()
            if tok.type == TokenType.MODIFIER:
                val = self.consume().value
                if val in ("recursive", "recursively"):
                    node.recursive = True
                elif val in ("force", "confirm", "yes", "all"):
                    node.force = True
            elif tok.type == TokenType.NUMBER:
                num = self.consume().value
                unit = self.consume(TokenType.UNIT)
                if unit:
                    node.days = num
            elif tok.type == TokenType.FOLDER_MARKER:      # ← ADD
                self.consume()
                node.is_folder = True

            elif tok.type == TokenType.DEST_MARKER:
                self.consume()   # consume "to"
                dest_tok = self.peek()
                if dest_tok:
                    node.destination = self.consume().value
            elif tok.type == TokenType.EXTENSION and not node.extension:
                node.extension = self.consume().value
            elif tok.type == TokenType.PATH and node.path == ".":
                node.path = self.consume().value
            elif tok.type == TokenType.PATTERN and not node.pattern:
                node.pattern = self.consume().value
            elif tok.type == TokenType.DEST_MARKER:
                self.consume()   # consume "to"
                # next token after "to" is the destination
                dest_tok = self.peek()
                if dest_tok:
                    node.destination = self.consume().value
            else:
                self.consume()  # skip IGNORED / unknown tokens


def parse(text: str) -> ASTNode:
    tokens = lex(text)
    if not tokens:
        raise SyntaxError("Empty input")
    return Parser(tokens).parse()
