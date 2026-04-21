from platform import node

from parser import ASTNode


VERB_INTENTS = {
    "list":      "LIST",
    "show":      "LIST",
    "display":   "LIST",
    "find":      "FIND",
    "search":    "SEARCH",
    "grep":      "SEARCH",
    "delete":    "DELETE",
    "remove":    "DELETE",
    "erase":     "DELETE",
    "cleanup":   "DELETE",
    "copy":      "COPY",
    "duplicate": "COPY",
    "create": "CREATE",
    "make":   "CREATE",
    "touch":  "CREATE",
    "copy": "COPY",
    "duplicate": "COPY",
    "mkdir":         "MKDIR",           
    "makedir":       "MKDIR",       
    "newfolder":     "MKDIR",       
    "rmdir":         "RMDIR",       
    "deletefolder":  "RMDIR",       
    "removefolder":  "RMDIR",       
    "rename":        "RENAME",      
    "move":          "RENAME",      
    "mv":            "RENAME",      
}


def analyze(node: ASTNode) -> ASTNode:
    intent = VERB_INTENTS.get(node.verb)
    if not intent:
        raise ValueError(f"Unknown verb '{node.verb}'.")
    node.verb = intent

    # Upgrade CREATE/DELETE + folder marker
    if intent == "CREATE" and node.is_folder:
        node.verb = "MKDIR"
        intent = "MKDIR"

    if intent == "DELETE" and node.is_folder:
        node.verb = "RMDIR"
        intent = "RMDIR"

    # Safety rules
    if intent == "DELETE" and not node.force:
        raise ValueError("DELETE requires 'force' or 'confirm' for safety.")

    if intent == "RMDIR" and not node.force:
        raise ValueError(
            "RMDIR requires 'force' or 'confirm' for safety. "
            "e.g. 'delete folder myfolder force'"
        )

    if intent == "MKDIR" and not node.pattern and not node.extension:
        raise ValueError(
            "MKDIR requires a folder name. "
            "e.g. 'create folder myfolder'"
        )

    if intent == "RENAME" and not node.destination:
        raise ValueError(
            "RENAME requires a destination. "
            "e.g. 'rename oldname.txt to newname.txt'"
        )

    # FIND/SEARCH fallback
    if intent in ("FIND", "SEARCH"):
        if not node.extension and not node.pattern:
            node.verb = "LIST"

    if intent == "SEARCH" and not node.pattern and node.extension:
        node.pattern  = node.extension
        node.extension = None

    if intent == "LIST" and (node.extension or node.pattern):
        node.verb = "FIND"

    if intent == "COPY" and not node.destination:
        raise ValueError(
            "COPY requires a destination. "
            "e.g. 'copy main.c to backup'"
        )

    return node