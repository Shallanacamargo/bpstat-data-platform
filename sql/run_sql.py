import sys
from pathlib import Path

import duckdb

consulta = Path(sys.argv[1]).read_text(encoding="utf-8")
print(duckdb.sql(consulta).df().to_string())