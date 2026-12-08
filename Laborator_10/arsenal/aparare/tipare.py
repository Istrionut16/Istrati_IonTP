import re

TIPAR_ESEC = re.compile(r"Failed password for (?:invalid user )?(\S+) from (\S+) port")
