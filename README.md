# IntelliShell — Compiler Design Edition

A natural language → shell command translator built as a **formal compiler pipeline**.

## Compiler Pipeline

```
User Input (Natural Language)
        │
        ▼
  ┌─────────────┐
  │    Lexer    │  lexer.py   →  Token stream
  └─────────────┘
        │
        ▼
  ┌─────────────┐
  │   Parser    │  parser.py  →  AST (ASTNode)
  └─────────────┘        (Recursive Descent)
        │
        ▼
  ┌──────────────────┐
  │Semantic Analyzer │  semantic.py → validated AST
  └──────────────────┘
        │
        ▼
  ┌─────────────┐
  │  IR Builder │  ir.py      →  CommandIR
  └─────────────┘
        │
        ▼
  ┌─────────────┐
  │  Code Gen   │  translator.py → shell command string
  └─────────────┘
        │
        ▼
  ┌─────────────┐
  │  Executor   │  executor.c → fork/exec via /bin/sh
  └─────────────┘
```

## Project Structure

```
INTELLISHELL/
├── ai_module/
│   ├── lexer.py        # Tokenizes NL input into typed tokens
│   ├── parser.py       # Recursive descent parser → ASTNode
│   ├── semantic.py     # Semantic analysis + validation rules
│   ├── ir.py           # CommandIR intermediate representation
│   └── translator.py   # IR → shell command (code generator)
└── shell_core/
    ├── main.c          # REPL loop
    ├── ai_module.c     # C ↔ Python bridge (popen)
    ├── executor.c      # fork/exec, pipeline, redirection
    ├── builtin.c       # cd, help, exit, clear-context
    └── Makefile
```

## Setup (WSL / Ubuntu)

No ML dependencies needed — pure Python standard library only.

### 1. Build the C shell

```bash
cd INTELLISHELL/shell_core
make
```

### 2. Run IntelliShell

```bash
./intellishell
```

## Usage Examples

```
>> list files
[cmd] ls -la

>> find all python files
[cmd] find . -name '*.py'

>> find .c files modified in last 7 days
[cmd] find . -name '*.c' -mtime -7

>> search for "error" recursively
[cmd] grep -r "error" .

>> list files recursively
[cmd] ls -la -R

>> delete .log files force
[cmd] rm -f *.log

>> ls -la | grep py        ← direct shell passthrough
>> cd ..                   ← built-in
>> help
>> exit
```

## Grammar

```
command      → verb_phrase modifier_list
verb_phrase  → VERB target
target       → EXTENSION | PATTERN | PATH | ε
modifier_list→ modifier modifier_list | ε
modifier     → MODIFIER | NUMBER UNIT
```

## Token Types

| Token | Examples |
|---|---|
| VERB | list, find, search, delete, copy, show |
| EXTENSION | .py, .c, .txt, py, c |
| PATTERN | "error", "main" |
| NUMBER | 7, 30 |
| UNIT | days, day |
| MODIFIER | recursive, force, confirm, yes |
| PATH | /home/user, . |
