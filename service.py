from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_monitored_folders(
    request: Request,
    db: Session,
):

    query = db.query(models.MonitoredFolders)

    monitored_folders_all = query.all()
    monitored_folders_all = (
        [new_data.to_dict() for new_data in monitored_folders_all]
        if monitored_folders_all
        else monitored_folders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"monitored_folders_all": monitored_folders_all},
    }
    return res


async def get_mail_alerts(
    request: Request,
    db: Session,
):

    query = db.query(models.MailAlerts)

    mail_alerts_all = query.all()
    mail_alerts_all = (
        [new_data.to_dict() for new_data in mail_alerts_all]
        if mail_alerts_all
        else mail_alerts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mail_alerts_all": mail_alerts_all},
    }
    return res


async def get_imap_accounts(
    request: Request,
    db: Session,
):

    query = db.query(models.ImapAccounts)

    imap_accounts_all = query.all()
    imap_accounts_all = (
        [new_data.to_dict() for new_data in imap_accounts_all]
        if imap_accounts_all
        else imap_accounts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"imap_accounts_all": imap_accounts_all},
    }
    return res


async def get_imap_accounts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ImapAccounts)
    query = query.filter(and_(models.ImapAccounts.id == id))

    imap_accounts_one = query.first()

    imap_accounts_one = (
        (
            imap_accounts_one.to_dict()
            if hasattr(imap_accounts_one, "to_dict")
            else vars(imap_accounts_one)
        )
        if imap_accounts_one
        else imap_accounts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"imap_accounts_one": imap_accounts_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJyYWh1bHNpc29kaWFAY2RhYy5pbiIsICJ1c2VyX2lkIjogIjc0MzkzOTM3OTdkOTQ2YmE5OGJhMWE5OTNhYzQ5ZjY0IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIjc0MzkzOTM3OTdkOTQ2YmE5OGJhMWE5OTNhYzQ5ZjY0IiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxNTAzODU5LCAiZXhwaXJ5X3RpbWUiOiAxNzgxNTAzODU5fftzusSOy6oTe0vsUn_A_kMLWpSFW1NZ0aW-ELbCSLxcecT4UltF_xAw_CgRJufB3ibmnCqD8BHOANTYNMCj8QE",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_75614def17ad4d9bb2be1658397f469c",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_imap_accounts(
    request: Request,
    db: Session,
    raw_data: schemas.PostImapAccounts,
):
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    host: str = raw_data.host
    port: Union[int, float] = raw_data.port
    username: str = raw_data.username
    password_encrypted: str = raw_data.password_encrypted
    use_tls: Union[int, float] = raw_data.use_tls
    connection_status: str = raw_data.connection_status
    last_synced_at_dt: str = convert_to_datetime(raw_data.last_synced_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "host": host,
        "port": port,
        "label": label,
        "use_tls": use_tls,
        "user_id": user_id,
        "username": username,
        "created_at_dt": created_at_dt,
        "connection_status": connection_status,
        "last_synced_at_dt": last_synced_at_dt,
        "password_encrypted": password_encrypted,
    }
    new_imap_accounts = models.ImapAccounts(**record_to_be_added)
    db.add(new_imap_accounts)
    db.commit()
    db.refresh(new_imap_accounts)
    imap_accounts_inserted_record = new_imap_accounts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"imap_accounts_inserted_record": imap_accounts_inserted_record},
    }
    return res


async def put_imap_accounts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutImapAccountsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    host: str = raw_data.host
    port: Union[int, float] = raw_data.port
    username: str = raw_data.username
    password_encrypted: str = raw_data.password_encrypted
    use_tls: Union[int, float] = raw_data.use_tls
    connection_status: str = raw_data.connection_status
    last_synced_at_dt: str = convert_to_datetime(raw_data.last_synced_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ImapAccounts)
    query = query.filter(and_(models.ImapAccounts.id == id))
    imap_accounts_edited_record = query.first()

    if imap_accounts_edited_record:
        for key, value in {
            "id": id,
            "host": host,
            "port": port,
            "label": label,
            "use_tls": use_tls,
            "user_id": user_id,
            "username": username,
            "created_at_dt": created_at_dt,
            "connection_status": connection_status,
            "last_synced_at_dt": last_synced_at_dt,
            "password_encrypted": password_encrypted,
        }.items():
            setattr(imap_accounts_edited_record, key, value)

        db.commit()

        db.refresh(imap_accounts_edited_record)

        imap_accounts_edited_record = (
            imap_accounts_edited_record.to_dict()
            if hasattr(imap_accounts_edited_record, "to_dict")
            else vars(imap_accounts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"imap_accounts_edited_record": imap_accounts_edited_record},
    }
    return res


async def delete_imap_accounts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ImapAccounts)
    query = query.filter(and_(models.ImapAccounts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        imap_accounts_deleted = record_to_delete.to_dict()
    else:
        imap_accounts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"imap_accounts_deleted": imap_accounts_deleted},
    }
    return res


async def get_monitored_folders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MonitoredFolders)
    query = query.filter(and_(models.MonitoredFolders.id == id))

    monitored_folders_one = query.first()

    monitored_folders_one = (
        (
            monitored_folders_one.to_dict()
            if hasattr(monitored_folders_one, "to_dict")
            else vars(monitored_folders_one)
        )
        if monitored_folders_one
        else monitored_folders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"monitored_folders_one": monitored_folders_one},
    }
    return res


async def post_monitored_folders(
    request: Request,
    db: Session,
    raw_data: schemas.PostMonitoredFolders,
):
    imap_account_id: Union[int, float] = raw_data.imap_account_id
    folder_path: str = raw_data.folder_path
    display_name: str = raw_data.display_name
    severity_level: str = raw_data.severity_level
    is_active: Union[int, float] = raw_data.is_active
    last_uid_seen: Union[int, float] = raw_data.last_uid_seen
    sync_interval_seconds: Union[int, float] = raw_data.sync_interval_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "folder_path": folder_path,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "last_uid_seen": last_uid_seen,
        "severity_level": severity_level,
        "imap_account_id": imap_account_id,
        "sync_interval_seconds": sync_interval_seconds,
    }
    new_monitored_folders = models.MonitoredFolders(**record_to_be_added)
    db.add(new_monitored_folders)
    db.commit()
    db.refresh(new_monitored_folders)
    monitored_folders_inserted_record = new_monitored_folders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "monitored_folders_inserted_record": monitored_folders_inserted_record
        },
    }
    return res


async def put_monitored_folders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMonitoredFoldersId,
):
    id: str = raw_data.id
    imap_account_id: Union[int, float] = raw_data.imap_account_id
    folder_path: str = raw_data.folder_path
    display_name: str = raw_data.display_name
    severity_level: str = raw_data.severity_level
    is_active: Union[int, float] = raw_data.is_active
    last_uid_seen: Union[int, float] = raw_data.last_uid_seen
    sync_interval_seconds: Union[int, float] = raw_data.sync_interval_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MonitoredFolders)
    query = query.filter(and_(models.MonitoredFolders.id == id))
    monitored_folders_edited_record = query.first()

    if monitored_folders_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "folder_path": folder_path,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "last_uid_seen": last_uid_seen,
            "severity_level": severity_level,
            "imap_account_id": imap_account_id,
            "sync_interval_seconds": sync_interval_seconds,
        }.items():
            setattr(monitored_folders_edited_record, key, value)

        db.commit()

        db.refresh(monitored_folders_edited_record)

        monitored_folders_edited_record = (
            monitored_folders_edited_record.to_dict()
            if hasattr(monitored_folders_edited_record, "to_dict")
            else vars(monitored_folders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"monitored_folders_edited_record": monitored_folders_edited_record},
    }
    return res


async def delete_monitored_folders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MonitoredFolders)
    query = query.filter(and_(models.MonitoredFolders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        monitored_folders_deleted = record_to_delete.to_dict()
    else:
        monitored_folders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"monitored_folders_deleted": monitored_folders_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """6pNfRfk5i5TBKM1_sp467cmb0rmoRKZhRsQBIxXzL5c="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_imap_sync_events(
    request: Request,
    db: Session,
):

    query = db.query(models.ImapSyncEvents)

    imap_sync_events_all = query.all()
    imap_sync_events_all = (
        [new_data.to_dict() for new_data in imap_sync_events_all]
        if imap_sync_events_all
        else imap_sync_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"imap_sync_events_all": imap_sync_events_all},
    }
    return res


async def get_imap_sync_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ImapSyncEvents)
    query = query.filter(and_(models.ImapSyncEvents.id == id))

    imap_sync_events_one = query.first()

    imap_sync_events_one = (
        (
            imap_sync_events_one.to_dict()
            if hasattr(imap_sync_events_one, "to_dict")
            else vars(imap_sync_events_one)
        )
        if imap_sync_events_one
        else imap_sync_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"imap_sync_events_one": imap_sync_events_one},
    }
    return res


async def post_imap_sync_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostImapSyncEvents,
):
    imap_account_id: Union[int, float] = raw_data.imap_account_id
    monitored_folder_id: Union[int, float] = raw_data.monitored_folder_id
    event_type: str = raw_data.event_type
    message: str = raw_data.message
    occurred_at_dt: str = convert_to_datetime(raw_data.occurred_at_dt)

    record_to_be_added = {
        "message": message,
        "event_type": event_type,
        "occurred_at_dt": occurred_at_dt,
        "imap_account_id": imap_account_id,
        "monitored_folder_id": monitored_folder_id,
    }
    new_imap_sync_events = models.ImapSyncEvents(**record_to_be_added)
    db.add(new_imap_sync_events)
    db.commit()
    db.refresh(new_imap_sync_events)
    imap_sync_events_inserted_record = new_imap_sync_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"imap_sync_events_inserted_record": imap_sync_events_inserted_record},
    }
    return res


async def put_imap_sync_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutImapSyncEventsId,
):
    id: str = raw_data.id
    imap_account_id: Union[int, float] = raw_data.imap_account_id
    monitored_folder_id: Union[int, float] = raw_data.monitored_folder_id
    event_type: str = raw_data.event_type
    message: str = raw_data.message
    occurred_at_dt: str = convert_to_datetime(raw_data.occurred_at_dt)

    query = db.query(models.ImapSyncEvents)
    query = query.filter(and_(models.ImapSyncEvents.id == id))
    imap_sync_events_edited_record = query.first()

    if imap_sync_events_edited_record:
        for key, value in {
            "id": id,
            "message": message,
            "event_type": event_type,
            "occurred_at_dt": occurred_at_dt,
            "imap_account_id": imap_account_id,
            "monitored_folder_id": monitored_folder_id,
        }.items():
            setattr(imap_sync_events_edited_record, key, value)

        db.commit()

        db.refresh(imap_sync_events_edited_record)

        imap_sync_events_edited_record = (
            imap_sync_events_edited_record.to_dict()
            if hasattr(imap_sync_events_edited_record, "to_dict")
            else vars(imap_sync_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"imap_sync_events_edited_record": imap_sync_events_edited_record},
    }
    return res


async def delete_imap_sync_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ImapSyncEvents)
    query = query.filter(and_(models.ImapSyncEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        imap_sync_events_deleted = record_to_delete.to_dict()
    else:
        imap_sync_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"imap_sync_events_deleted": imap_sync_events_deleted},
    }
    return res


async def get_mail_alert_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.MailAlertTags)

    mail_alert_tags_all = query.all()
    mail_alert_tags_all = (
        [new_data.to_dict() for new_data in mail_alert_tags_all]
        if mail_alert_tags_all
        else mail_alert_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mail_alert_tags_all": mail_alert_tags_all},
    }
    return res


async def get_mail_alert_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MailAlertTags)
    query = query.filter(and_(models.MailAlertTags.id == id))

    mail_alert_tags_one = query.first()

    mail_alert_tags_one = (
        (
            mail_alert_tags_one.to_dict()
            if hasattr(mail_alert_tags_one, "to_dict")
            else vars(mail_alert_tags_one)
        )
        if mail_alert_tags_one
        else mail_alert_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mail_alert_tags_one": mail_alert_tags_one},
    }
    return res


async def post_mail_alert_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostMailAlertTags,
):
    mail_alert_id: Union[int, float] = raw_data.mail_alert_id
    alert_tag_id: Union[int, float] = raw_data.alert_tag_id
    tagged_by_user_id: Union[int, float] = raw_data.tagged_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "alert_tag_id": alert_tag_id,
        "created_at_dt": created_at_dt,
        "mail_alert_id": mail_alert_id,
        "tagged_by_user_id": tagged_by_user_id,
    }
    new_mail_alert_tags = models.MailAlertTags(**record_to_be_added)
    db.add(new_mail_alert_tags)
    db.commit()
    db.refresh(new_mail_alert_tags)
    mail_alert_tags_inserted_record = new_mail_alert_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mail_alert_tags_inserted_record": mail_alert_tags_inserted_record},
    }
    return res


async def put_mail_alert_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMailAlertTagsId,
):
    id: str = raw_data.id
    mail_alert_id: Union[int, float] = raw_data.mail_alert_id
    alert_tag_id: Union[int, float] = raw_data.alert_tag_id
    tagged_by_user_id: Union[int, float] = raw_data.tagged_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MailAlertTags)
    query = query.filter(and_(models.MailAlertTags.id == id))
    mail_alert_tags_edited_record = query.first()

    if mail_alert_tags_edited_record:
        for key, value in {
            "id": id,
            "alert_tag_id": alert_tag_id,
            "created_at_dt": created_at_dt,
            "mail_alert_id": mail_alert_id,
            "tagged_by_user_id": tagged_by_user_id,
        }.items():
            setattr(mail_alert_tags_edited_record, key, value)

        db.commit()

        db.refresh(mail_alert_tags_edited_record)

        mail_alert_tags_edited_record = (
            mail_alert_tags_edited_record.to_dict()
            if hasattr(mail_alert_tags_edited_record, "to_dict")
            else vars(mail_alert_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mail_alert_tags_edited_record": mail_alert_tags_edited_record},
    }
    return res


async def delete_mail_alert_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MailAlertTags)
    query = query.filter(and_(models.MailAlertTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mail_alert_tags_deleted = record_to_delete.to_dict()
    else:
        mail_alert_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mail_alert_tags_deleted": mail_alert_tags_deleted},
    }
    return res


async def get_mail_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MailAlerts)
    query = query.filter(and_(models.MailAlerts.id == id))

    mail_alerts_one = query.first()

    mail_alerts_one = (
        (
            mail_alerts_one.to_dict()
            if hasattr(mail_alerts_one, "to_dict")
            else vars(mail_alerts_one)
        )
        if mail_alerts_one
        else mail_alerts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mail_alerts_one": mail_alerts_one},
    }
    return res


async def post_mail_alerts(
    request: Request,
    db: Session,
    raw_data: schemas.PostMailAlerts,
):
    monitored_folder_id: Union[int, float] = raw_data.monitored_folder_id
    uid: Union[int, float] = raw_data.uid
    sender_name: str = raw_data.sender_name
    sender_email: str = raw_data.sender_email
    subject: str = raw_data.subject
    body_text: str = raw_data.body_text
    body_html: str = raw_data.body_html
    raw_headers: str = raw_data.raw_headers
    severity_level: str = raw_data.severity_level
    status: str = raw_data.status
    acknowledged_by_user_id: Union[int, float] = raw_data.acknowledged_by_user_id
    acknowledged_at_dt: str = convert_to_datetime(raw_data.acknowledged_at_dt)
    received_at_dt: str = convert_to_datetime(raw_data.received_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "uid": uid,
        "status": status,
        "subject": subject,
        "body_html": body_html,
        "body_text": body_text,
        "raw_headers": raw_headers,
        "sender_name": sender_name,
        "sender_email": sender_email,
        "created_at_dt": created_at_dt,
        "received_at_dt": received_at_dt,
        "severity_level": severity_level,
        "acknowledged_at_dt": acknowledged_at_dt,
        "monitored_folder_id": monitored_folder_id,
        "acknowledged_by_user_id": acknowledged_by_user_id,
    }
    new_mail_alerts = models.MailAlerts(**record_to_be_added)
    db.add(new_mail_alerts)
    db.commit()
    db.refresh(new_mail_alerts)
    mail_alerts_inserted_record = new_mail_alerts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mail_alerts_inserted_record": mail_alerts_inserted_record},
    }
    return res


async def put_mail_alerts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMailAlertsId,
):
    id: str = raw_data.id
    monitored_folder_id: Union[int, float] = raw_data.monitored_folder_id
    uid: Union[int, float] = raw_data.uid
    sender_name: str = raw_data.sender_name
    sender_email: str = raw_data.sender_email
    subject: str = raw_data.subject
    body_text: str = raw_data.body_text
    body_html: str = raw_data.body_html
    raw_headers: str = raw_data.raw_headers
    severity_level: str = raw_data.severity_level
    status: str = raw_data.status
    acknowledged_by_user_id: Union[int, float] = raw_data.acknowledged_by_user_id
    acknowledged_at_dt: str = convert_to_datetime(raw_data.acknowledged_at_dt)
    received_at_dt: str = convert_to_datetime(raw_data.received_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MailAlerts)
    query = query.filter(and_(models.MailAlerts.id == id))
    mail_alerts_edited_record = query.first()

    if mail_alerts_edited_record:
        for key, value in {
            "id": id,
            "uid": uid,
            "status": status,
            "subject": subject,
            "body_html": body_html,
            "body_text": body_text,
            "raw_headers": raw_headers,
            "sender_name": sender_name,
            "sender_email": sender_email,
            "created_at_dt": created_at_dt,
            "received_at_dt": received_at_dt,
            "severity_level": severity_level,
            "acknowledged_at_dt": acknowledged_at_dt,
            "monitored_folder_id": monitored_folder_id,
            "acknowledged_by_user_id": acknowledged_by_user_id,
        }.items():
            setattr(mail_alerts_edited_record, key, value)

        db.commit()

        db.refresh(mail_alerts_edited_record)

        mail_alerts_edited_record = (
            mail_alerts_edited_record.to_dict()
            if hasattr(mail_alerts_edited_record, "to_dict")
            else vars(mail_alerts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mail_alerts_edited_record": mail_alerts_edited_record},
    }
    return res


async def delete_mail_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MailAlerts)
    query = query.filter(and_(models.MailAlerts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mail_alerts_deleted = record_to_delete.to_dict()
    else:
        mail_alerts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mail_alerts_deleted": mail_alerts_deleted},
    }
    return res


async def get_notification_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationPreferences)

    notification_preferences_all = query.all()
    notification_preferences_all = (
        [new_data.to_dict() for new_data in notification_preferences_all]
        if notification_preferences_all
        else notification_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_all": notification_preferences_all},
    }
    return res


async def get_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    notification_preferences_one = query.first()

    notification_preferences_one = (
        (
            notification_preferences_one.to_dict()
            if hasattr(notification_preferences_one, "to_dict")
            else vars(notification_preferences_one)
        )
        if notification_preferences_one
        else notification_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_one": notification_preferences_one},
    }
    return res


async def post_notification_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    browser_notifications_enabled: Union[int, float] = (
        raw_data.browser_notifications_enabled
    )
    audio_alerts_enabled: Union[int, float] = raw_data.audio_alerts_enabled
    notify_on_severity: str = raw_data.notify_on_severity
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "notify_on_severity": notify_on_severity,
        "audio_alerts_enabled": audio_alerts_enabled,
        "browser_notifications_enabled": browser_notifications_enabled,
    }
    new_notification_preferences = models.NotificationPreferences(**record_to_be_added)
    db.add(new_notification_preferences)
    db.commit()
    db.refresh(new_notification_preferences)
    notification_preferences_inserted_record = new_notification_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_inserted_record": notification_preferences_inserted_record
        },
    }
    return res


async def put_notification_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    browser_notifications_enabled: Union[int, float] = (
        raw_data.browser_notifications_enabled
    )
    audio_alerts_enabled: Union[int, float] = raw_data.audio_alerts_enabled
    notify_on_severity: str = raw_data.notify_on_severity
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))
    notification_preferences_edited_record = query.first()

    if notification_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "notify_on_severity": notify_on_severity,
            "audio_alerts_enabled": audio_alerts_enabled,
            "browser_notifications_enabled": browser_notifications_enabled,
        }.items():
            setattr(notification_preferences_edited_record, key, value)

        db.commit()

        db.refresh(notification_preferences_edited_record)

        notification_preferences_edited_record = (
            notification_preferences_edited_record.to_dict()
            if hasattr(notification_preferences_edited_record, "to_dict")
            else vars(notification_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_edited_record": notification_preferences_edited_record
        },
    }
    return res


async def get_alert_action_log(
    request: Request,
    db: Session,
):

    query = db.query(models.AlertActionLog)

    alert_action_log_all = query.all()
    alert_action_log_all = (
        [new_data.to_dict() for new_data in alert_action_log_all]
        if alert_action_log_all
        else alert_action_log_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_action_log_all": alert_action_log_all},
    }
    return res


async def delete_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_preferences_deleted = record_to_delete.to_dict()
    else:
        notification_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_deleted": notification_preferences_deleted},
    }
    return res


async def get_alert_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.AlertTags)

    alert_tags_all = query.all()
    alert_tags_all = (
        [new_data.to_dict() for new_data in alert_tags_all]
        if alert_tags_all
        else alert_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_tags_all": alert_tags_all},
    }
    return res


async def get_alert_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AlertTags)
    query = query.filter(and_(models.AlertTags.id == id))

    alert_tags_one = query.first()

    alert_tags_one = (
        (
            alert_tags_one.to_dict()
            if hasattr(alert_tags_one, "to_dict")
            else vars(alert_tags_one)
        )
        if alert_tags_one
        else alert_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_tags_one": alert_tags_one},
    }
    return res


async def post_alert_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostAlertTags,
):
    label: str = raw_data.label
    color_hex: str = raw_data.color_hex
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "label": label,
        "color_hex": color_hex,
        "created_at_dt": created_at_dt,
    }
    new_alert_tags = models.AlertTags(**record_to_be_added)
    db.add(new_alert_tags)
    db.commit()
    db.refresh(new_alert_tags)
    alert_tags_inserted_record = new_alert_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_tags_inserted_record": alert_tags_inserted_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """6pNfRfk5i5TBKM1_sp467cmb0rmoRKZhRsQBIxXzL5c="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_alert_action_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AlertActionLog)
    query = query.filter(and_(models.AlertActionLog.id == id))

    alert_action_log_one = query.first()

    alert_action_log_one = (
        (
            alert_action_log_one.to_dict()
            if hasattr(alert_action_log_one, "to_dict")
            else vars(alert_action_log_one)
        )
        if alert_action_log_one
        else alert_action_log_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_action_log_one": alert_action_log_one},
    }
    return res


async def post_alert_action_log(
    request: Request,
    db: Session,
    raw_data: schemas.PostAlertActionLog,
):
    mail_alert_id: Union[int, float] = raw_data.mail_alert_id
    performed_by_user_id: Union[int, float] = raw_data.performed_by_user_id
    action: str = raw_data.action
    note: str = raw_data.note
    performed_at_dt: str = convert_to_datetime(raw_data.performed_at_dt)

    record_to_be_added = {
        "note": note,
        "action": action,
        "mail_alert_id": mail_alert_id,
        "performed_at_dt": performed_at_dt,
        "performed_by_user_id": performed_by_user_id,
    }
    new_alert_action_log = models.AlertActionLog(**record_to_be_added)
    db.add(new_alert_action_log)
    db.commit()
    db.refresh(new_alert_action_log)
    alert_action_log_inserted_record = new_alert_action_log.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_action_log_inserted_record": alert_action_log_inserted_record},
    }
    return res


async def put_alert_action_log_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAlertActionLogId,
):
    id: str = raw_data.id
    mail_alert_id: Union[int, float] = raw_data.mail_alert_id
    performed_by_user_id: Union[int, float] = raw_data.performed_by_user_id
    action: str = raw_data.action
    note: str = raw_data.note
    performed_at_dt: str = convert_to_datetime(raw_data.performed_at_dt)

    query = db.query(models.AlertActionLog)
    query = query.filter(and_(models.AlertActionLog.id == id))
    alert_action_log_edited_record = query.first()

    if alert_action_log_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "action": action,
            "mail_alert_id": mail_alert_id,
            "performed_at_dt": performed_at_dt,
            "performed_by_user_id": performed_by_user_id,
        }.items():
            setattr(alert_action_log_edited_record, key, value)

        db.commit()

        db.refresh(alert_action_log_edited_record)

        alert_action_log_edited_record = (
            alert_action_log_edited_record.to_dict()
            if hasattr(alert_action_log_edited_record, "to_dict")
            else vars(alert_action_log_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_action_log_edited_record": alert_action_log_edited_record},
    }
    return res


async def delete_alert_action_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AlertActionLog)
    query = query.filter(and_(models.AlertActionLog.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        alert_action_log_deleted = record_to_delete.to_dict()
    else:
        alert_action_log_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_action_log_deleted": alert_action_log_deleted},
    }
    return res


async def put_alert_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAlertTagsId,
):
    id: str = raw_data.id
    label: str = raw_data.label
    color_hex: str = raw_data.color_hex
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AlertTags)
    query = query.filter(and_(models.AlertTags.id == id))
    alert_tags_edited_record = query.first()

    if alert_tags_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "color_hex": color_hex,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(alert_tags_edited_record, key, value)

        db.commit()

        db.refresh(alert_tags_edited_record)

        alert_tags_edited_record = (
            alert_tags_edited_record.to_dict()
            if hasattr(alert_tags_edited_record, "to_dict")
            else vars(alert_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_tags_edited_record": alert_tags_edited_record},
    }
    return res


async def delete_alert_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AlertTags)
    query = query.filter(and_(models.AlertTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        alert_tags_deleted = record_to_delete.to_dict()
    else:
        alert_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_tags_deleted": alert_tags_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """6pNfRfk5i5TBKM1_sp467cmb0rmoRKZhRsQBIxXzL5c=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
