from app.db import engine, Base
from app import models

Base.metadata.create_all(engine)
print("Tables created")