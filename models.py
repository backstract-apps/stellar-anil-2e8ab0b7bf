from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AlertActionLog(Base):
    __tablename__ = "alert_action_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    mail_alert_id = Column(Integer)
    performed_by_user_id = Column(Integer)
    action = Column(String)
    note = Column(String, nullable=True)
    performed_at_dt = Column(DateTime, server_default=text_sql("now()"))


class AlertTags(Base):
    __tablename__ = "alert_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    label = Column(String)
    color_hex = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ImapAccounts(Base):
    __tablename__ = "imap_accounts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    label = Column(String)
    host = Column(String)
    port = Column(Integer)
    username = Column(String)
    password_encrypted = Column(String)
    use_tls = Column(Integer)
    connection_status = Column(String)
    last_synced_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ImapSyncEvents(Base):
    __tablename__ = "imap_sync_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    imap_account_id = Column(Integer)
    monitored_folder_id = Column(Integer, nullable=True)
    event_type = Column(String)
    message = Column(String, nullable=True)
    occurred_at_dt = Column(DateTime, server_default=text_sql("now()"))


class MailAlertTags(Base):
    __tablename__ = "mail_alert_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    mail_alert_id = Column(Integer)
    alert_tag_id = Column(Integer)
    tagged_by_user_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MailAlerts(Base):
    __tablename__ = "mail_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    monitored_folder_id = Column(Integer)
    uid = Column(Integer)
    sender_name = Column(String, nullable=True)
    sender_email = Column(String)
    subject = Column(String)
    body_text = Column(String, nullable=True)
    body_html = Column(String, nullable=True)
    raw_headers = Column(String, nullable=True)
    severity_level = Column(String)
    status = Column(String)
    acknowledged_by_user_id = Column(Integer, nullable=True)
    acknowledged_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    received_at_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MonitoredFolders(Base):
    __tablename__ = "monitored_folders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    imap_account_id = Column(Integer)
    folder_path = Column(String)
    display_name = Column(String)
    severity_level = Column(String)
    is_active = Column(Integer)
    last_uid_seen = Column(Integer)
    sync_interval_seconds = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationPreferences(Base):
    __tablename__ = "notification_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    browser_notifications_enabled = Column(Integer)
    audio_alerts_enabled = Column(Integer)
    notify_on_severity = Column(String)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


