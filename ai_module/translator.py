import sys
import os

# Add ai_module directory to path so imports work from anywhere
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from parser import parse
from semantic import analyze
from ir import Intent, CommandIR

# -----------------------------
# IR Builder — uses compiler pipeline
# -----------------------------
def build_ir(text: str) -> CommandIR:
    ast = parse(text)
    ast = analyze(ast)
    return CommandIR(
        intent      = Intent(ast.verb),
        path        = ast.path,
        extension   = ast.extension,
        pattern     = ast.pattern,
        days        = ast.days,
        recursive   = ast.recursive,
        force       = ast.force,
        destination = ast.destination,
    )


# -----------------------------
# IR → Shell Code Generator
# -----------------------------
def ir_to_shell(ir: CommandIR) -> str:
    if ir.intent == Intent.CREATE:
        if ir.pattern:
            return f"touch {ir.pattern}"
        elif ir.extension:
            return f"touch newfile.{ir.extension}"
        return "touch newfile"
    # MKDIR — create folder
    if ir.intent == Intent.MKDIR:
        folder_name = ir.pattern or ir.extension or "new_folder"
        cmd = "mkdir"
        if ir.recursive:
            cmd += " -p"     # -p creates parent dirs too
        cmd += f" {folder_name}"
        return cmd

    # RMDIR — delete folder
    if ir.intent == Intent.RMDIR:
        folder_name = ir.pattern or ir.extension or None
        if not folder_name:
            return "echo '[IntelliShell Error] No folder name given'"
        cmd = "rm -rf" if ir.force else "rmdir"
        cmd += f" {folder_name}"
        return cmd

# RENAME — rename file or folder
    if ir.intent == Intent.RENAME:
        source = ir.pattern or ir.extension
        if not source or not ir.destination:
            return "echo '[IntelliShell Error] RENAME needs source and destination'"
        return f"mv {source} {ir.destination}"
    if ir.intent == Intent.LIST:
        if ir.extension:
            # has extension → treat like FIND
            cmd = f"find {ir.path} -name '*.{ir.extension}'"
            if ir.recursive:
                cmd += " -type f"
            return cmd
        return "ls -la -R" if ir.recursive else "ls -la"

    if ir.intent == Intent.FIND:
        cmd = f"find {ir.path}"
        if ir.pattern:
            cmd += f" -name '{ir.pattern}'"      # handles "test.log" exact file
        elif ir.extension:
            cmd += f" -name '*.{ir.extension}'"  # handles ".c" wildcard
        if ir.days is not None:
            cmd += f" -mtime -{ir.days}"
        return cmd

    if ir.intent == Intent.SEARCH:
        if not ir.pattern:
            raise ValueError("SEARCH requires a pattern")
        cmd = "grep"
        if ir.recursive:
            cmd += " -r"
        cmd += f" \"{ir.pattern}\" {ir.path}"
        return cmd

    if ir.intent == Intent.DELETE:
        cmd = "rm"
        if ir.recursive:
            cmd += " -r"
        if ir.force:
            cmd += " -f"
        if ir.pattern:
            cmd += f" {ir.pattern}"        # handles "test.log" → rm -f test.log
        elif ir.extension:
            cmd += f" *.{ir.extension}"    # handles ".log" → rm -f *.log
        else:
            cmd += " *"
        return cmd

    if ir.intent == Intent.COPY:
        if not ir.destination:
            return "echo '[IntelliShell Error] COPY needs a destination'"
        cmd = "cp"
        if ir.recursive:
            cmd += " -r"
        if ir.pattern:
            cmd += f" {ir.pattern} {ir.destination}"      # exact file
        elif ir.extension:
            cmd += f" *.{ir.extension} {ir.destination}"  # wildcard
        else:
            cmd += f" * {ir.destination}"                 # everything
        return cmd

    raise ValueError(f"Unsupported intent: {ir.intent}")


# -----------------------------
# Public entry point
# -----------------------------
def translate(text: str) -> str:
    try:
        ir = build_ir(text)
        return ir_to_shell(ir)
    except (SyntaxError, ValueError) as e:
        # Remove all quotes from error message to prevent shell syntax errors
        msg = str(e).replace("'", "").replace('"', "").replace("(", "").replace(")", "")
        return f"echo '[IntelliShell Error] {msg}'"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("echo '[IntelliShell] No input provided'")
        sys.exit(0)
    text = " ".join(sys.argv[1:])
    print(translate(text), flush=True)
