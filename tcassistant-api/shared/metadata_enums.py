from dataclasses import dataclass
from enum import Enum

class SourceTypes(Enum):
    MCHelp='mchelp'
    BDD = 'bdd'

class Platforms(Enum):
    Server=0
    Windows=1
    Apple=2
    Android=3
    Linux=4
    Chrome=5
    Common=6
