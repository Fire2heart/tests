# scripts

import asyncio
from app.database.maintain_db import create_engine, reset_db, check_connection, Base
from app.database.real_db import DATABASE_URL

engine = create_engine(DATABASE_URL, False)

# asyncio.run(reset_db(engine, Base))
# asyncio.run(check_connection(engine))
