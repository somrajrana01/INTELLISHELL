from enum import Enum, auto
import re


class TokenType(Enum):
    VERB      = auto()   # list, find, search, delete, copy
    EXTENSION = auto()   # .py, .c, .txt
    PATTERN   = auto()   # "error"
    NUMBER    = auto()   # 7
    UNIT      = auto()   # days
    MODIFIER  = auto()   # recursive, force, all
    PATH      = auto()   # /home/somraj
    IGNORED   = auto()   # stopwords
    DEST_MARKER = auto() # for COPY: "to", "into", "in"
    FOLDER_MARKER = auto()   # marks "folder" or "directory" keyword



VERBS = {
    "list", "show", "display", "find", "search", "grep",
    "delete", "remove", "erase", "cleanup", "copy", "duplicate",  "create", "make", "touch",
    "mkdir", "makedir", "newfolder",           
    "rmdir", "deletefolder", "removefolder",   
    "rename", "move", "mv",                    
}

MODIFIERS = {
    "recursive", "recursively", "force", "confirm",
    "yes", "everything", "all"
}

STOPWORDS = {
    "a", "the", "in", "for", "of", "files", "file",
    "last", "modified", "with", "extension", "ext",
    "inside",  "subdirectories",
    "contents", "me", "please", "my"
}

KNOWN_EXTENSIONS = {
    "python", "py", "c", "cpp", "h", "java", "js", "ts",
    "txt", "log", "sh", "md", "json", "xml", "html", "css",
    "o", "out", "exe", "pdf", "csv"
}

class Token:
    def __init__(self, type: TokenType, value):
        self.type  = type
        self.value = value

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r})"


def lex(text: str) -> list:
    tokens = []
    # Handle quoted patterns before splitting
    quoted_pattern = re.compile(r'"([^"]+)"')
    quoted_matches = {}
    def replace_quoted(m):
        key = f"__QUOTED_{len(quoted_matches)}__"
        quoted_matches[key] = m.group(1)
        return key
    text_proc = quoted_pattern.sub(replace_quoted, text.lower())

    words = text_proc.split()
    i = 0
    while i < len(words):
        w = words[i]

         # Always drop stopwords first before any other check
        if w in STOPWORDS:
            i += 1
            continue
        # Restore quoted patterns
        if w in quoted_matches:
            tokens.append(Token(TokenType.PATTERN, quoted_matches[w]))

        elif w in VERBS:
            tokens.append(Token(TokenType.VERB, w))
        
        elif w == "to":                                    
            tokens.append(Token(TokenType.DEST_MARKER, w))

        elif w in ("folder", "directory", "dir"):    
            tokens.append(Token(TokenType.FOLDER_MARKER, w))
        
        elif re.match(r'^\.\w+$', w):
            tokens.append(Token(TokenType.EXTENSION, w[1:]))
        elif re.match(r'^\*\.\w+$', w):
            tokens.append(Token(TokenType.EXTENSION, w[2:]))

        elif re.match(r'^\w+\.\w+$', w):
            tokens.append(Token(TokenType.PATTERN, w)) 

        elif re.match(r'^\*\.\w+$', w):
            tokens.append(Token(TokenType.EXTENSION, w[2:]))

        elif re.match(r'^\d+$', w):
            tokens.append(Token(TokenType.NUMBER, int(w)))

        elif w in ("days", "day"):
            tokens.append(Token(TokenType.UNIT, w))

        elif w in MODIFIERS:
            tokens.append(Token(TokenType.MODIFIER, w))

        elif w.startswith("/") or w.startswith("~") or w == ".":
            tokens.append(Token(TokenType.PATH, w))

        elif w not in STOPWORDS:
            if w in KNOWN_EXTENSIONS:
                tokens.append(Token(TokenType.EXTENSION, w))
            elif re.match(r'^[a-z]{1,5}$', w) and w not in VERBS:
                tokens.append(Token(TokenType.EXTENSION, w))
            else:
                tokens.append(Token(TokenType.PATTERN, w))

        i += 1
    return tokens
