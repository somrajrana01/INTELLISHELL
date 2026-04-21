from enum import Enum
from dataclasses import dataclass
from typing import Optional


class Intent(Enum):
    LIST   = "LIST"
    FIND   = "FIND"
    DELETE = "DELETE"
    SEARCH = "SEARCH"
    COPY   = "COPY"
    CREATE = "CREATE" 
    MKDIR  = "MKDIR"    
    RMDIR  = "RMDIR"    
    RENAME = "RENAME"   




@dataclass
class CommandIR:
    intent:    Intent
    path:      str            = "."
    extension: Optional[str]  = None
    pattern:   Optional[str]  = None
    days:      Optional[int]  = None
    recursive: bool           = False
    force:     bool           = False
    destination: Optional[str] = None
