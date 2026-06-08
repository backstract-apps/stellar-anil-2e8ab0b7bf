

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-75614def17ad4d9bb2be1658397f469c-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA4OTkwMjksInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhNWRhLTk1MDEtNzE2YS05YTI0LTk3Y2NmYjUzY2YxMSJdfSwicnciOnsibnMiOlsiMDE5ZWE1ZGEtOTUwMS03MTZhLTlhMjQtOTdjY2ZiNTNjZjExIl19fSwicmlkIjoiMWNjZjIyNTctMDVmNi00OGZiLWJmODItNDhhOTVkMGM4NDBiIn0.S5e1oPlBdNNA47ssrZkQiTj9h27PXDye2pPVBIfwb9wruo387CqZcIO9R5r7xRXd1EPV7CxGjW3OytSDbA-RBA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

