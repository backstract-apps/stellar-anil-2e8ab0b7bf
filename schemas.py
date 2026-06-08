from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AlertActionLog(BaseModel):
    mail_alert_id: int
    performed_by_user_id: int
    action: str
    note: Optional[str]=None
    performed_at_dt: Any


class ReadAlertActionLog(BaseModel):
    mail_alert_id: int
    performed_by_user_id: int
    action: str
    note: Optional[str]=None
    performed_at_dt: Any
    class Config:
        from_attributes = True


class AlertTags(BaseModel):
    label: str
    color_hex: str
    created_at_dt: Optional[Any]=None


class ReadAlertTags(BaseModel):
    label: str
    color_hex: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ImapAccounts(BaseModel):
    user_id: int
    label: str
    host: str
    port: int
    username: str
    password_encrypted: str
    use_tls: int
    connection_status: str
    last_synced_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadImapAccounts(BaseModel):
    user_id: int
    label: str
    host: str
    port: int
    username: str
    password_encrypted: str
    use_tls: int
    connection_status: str
    last_synced_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ImapSyncEvents(BaseModel):
    imap_account_id: int
    monitored_folder_id: Optional[Union[int, float]]=None
    event_type: str
    message: Optional[str]=None
    occurred_at_dt: Any


class ReadImapSyncEvents(BaseModel):
    imap_account_id: int
    monitored_folder_id: Optional[Union[int, float]]=None
    event_type: str
    message: Optional[str]=None
    occurred_at_dt: Any
    class Config:
        from_attributes = True


class MailAlertTags(BaseModel):
    mail_alert_id: int
    alert_tag_id: int
    tagged_by_user_id: int
    created_at_dt: Optional[Any]=None


class ReadMailAlertTags(BaseModel):
    mail_alert_id: int
    alert_tag_id: int
    tagged_by_user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MailAlerts(BaseModel):
    monitored_folder_id: int
    uid: int
    sender_name: Optional[str]=None
    sender_email: str
    subject: str
    body_text: Optional[str]=None
    body_html: Optional[str]=None
    raw_headers: Optional[str]=None
    severity_level: str
    status: str
    acknowledged_by_user_id: Optional[Union[int, float]]=None
    acknowledged_at_dt: Optional[Any]=None
    received_at_dt: Any
    created_at_dt: Optional[Any]=None


class ReadMailAlerts(BaseModel):
    monitored_folder_id: int
    uid: int
    sender_name: Optional[str]=None
    sender_email: str
    subject: str
    body_text: Optional[str]=None
    body_html: Optional[str]=None
    raw_headers: Optional[str]=None
    severity_level: str
    status: str
    acknowledged_by_user_id: Optional[Union[int, float]]=None
    acknowledged_at_dt: Optional[Any]=None
    received_at_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MonitoredFolders(BaseModel):
    imap_account_id: int
    folder_path: str
    display_name: str
    severity_level: str
    is_active: int
    last_uid_seen: int
    sync_interval_seconds: int
    created_at_dt: Optional[Any]=None


class ReadMonitoredFolders(BaseModel):
    imap_account_id: int
    folder_path: str
    display_name: str
    severity_level: str
    is_active: int
    last_uid_seen: int
    sync_interval_seconds: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationPreferences(BaseModel):
    user_id: int
    browser_notifications_enabled: int
    audio_alerts_enabled: int
    notify_on_severity: str
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadNotificationPreferences(BaseModel):
    user_id: int
    browser_notifications_enabled: int
    audio_alerts_enabled: int
    notify_on_severity: str
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostImapAccounts(BaseModel):
    user_id: Union[int, float] = Field(...)
    label: str = Field(..., max_length=100)
    host: str = Field(..., max_length=255)
    port: Union[int, float] = Field(...)
    username: str = Field(..., max_length=255)
    password_encrypted: str = Field(..., max_length=100)
    use_tls: Union[int, float] = Field(...)
    connection_status: str = Field(..., max_length=20)
    last_synced_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutImapAccountsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    label: str = Field(..., max_length=100)
    host: str = Field(..., max_length=255)
    port: Union[int, float] = Field(...)
    username: str = Field(..., max_length=255)
    password_encrypted: str = Field(..., max_length=100)
    use_tls: Union[int, float] = Field(...)
    connection_status: str = Field(..., max_length=20)
    last_synced_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMonitoredFolders(BaseModel):
    imap_account_id: Union[int, float] = Field(...)
    folder_path: str = Field(..., max_length=500)
    display_name: str = Field(..., max_length=100)
    severity_level: str = Field(..., max_length=20)
    is_active: Union[int, float] = Field(...)
    last_uid_seen: Union[int, float] = Field(...)
    sync_interval_seconds: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMonitoredFoldersId(BaseModel):
    id: str = Field(..., max_length=100)
    imap_account_id: Union[int, float] = Field(...)
    folder_path: str = Field(..., max_length=500)
    display_name: str = Field(..., max_length=100)
    severity_level: str = Field(..., max_length=20)
    is_active: Union[int, float] = Field(...)
    last_uid_seen: Union[int, float] = Field(...)
    sync_interval_seconds: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostImapSyncEvents(BaseModel):
    imap_account_id: Union[int, float] = Field(...)
    monitored_folder_id: Optional[Union[int, float]]=None
    event_type: str = Field(..., max_length=50)
    message: Optional[str]=None
    occurred_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutImapSyncEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    imap_account_id: Union[int, float] = Field(...)
    monitored_folder_id: Optional[Union[int, float]]=None
    event_type: str = Field(..., max_length=50)
    message: Optional[str]=None
    occurred_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostMailAlertTags(BaseModel):
    mail_alert_id: Union[int, float] = Field(...)
    alert_tag_id: Union[int, float] = Field(...)
    tagged_by_user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMailAlertTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    mail_alert_id: Union[int, float] = Field(...)
    alert_tag_id: Union[int, float] = Field(...)
    tagged_by_user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMailAlerts(BaseModel):
    monitored_folder_id: Union[int, float] = Field(...)
    uid: Union[int, float] = Field(...)
    sender_name: Optional[str]=None
    sender_email: str = Field(..., max_length=255)
    subject: str = Field(..., max_length=500)
    body_text: Optional[str]=None
    body_html: Optional[str]=None
    raw_headers: Optional[str]=None
    severity_level: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    acknowledged_by_user_id: Optional[Union[int, float]]=None
    acknowledged_at_dt: Optional[str]=None
    received_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMailAlertsId(BaseModel):
    id: str = Field(..., max_length=100)
    monitored_folder_id: Union[int, float] = Field(...)
    uid: Union[int, float] = Field(...)
    sender_name: Optional[str]=None
    sender_email: str = Field(..., max_length=255)
    subject: str = Field(..., max_length=500)
    body_text: Optional[str]=None
    body_html: Optional[str]=None
    raw_headers: Optional[str]=None
    severity_level: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    acknowledged_by_user_id: Optional[Union[int, float]]=None
    acknowledged_at_dt: Optional[str]=None
    received_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationPreferences(BaseModel):
    user_id: Union[int, float] = Field(...)
    browser_notifications_enabled: Union[int, float] = Field(...)
    audio_alerts_enabled: Union[int, float] = Field(...)
    notify_on_severity: str = Field(..., max_length=100)
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    browser_notifications_enabled: Union[int, float] = Field(...)
    audio_alerts_enabled: Union[int, float] = Field(...)
    notify_on_severity: str = Field(..., max_length=100)
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAlertTags(BaseModel):
    label: str = Field(..., max_length=100)
    color_hex: str = Field(..., max_length=7)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAlertActionLog(BaseModel):
    mail_alert_id: Union[int, float] = Field(...)
    performed_by_user_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=50)
    note: Optional[str]=None
    performed_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutAlertActionLogId(BaseModel):
    id: str = Field(..., max_length=100)
    mail_alert_id: Union[int, float] = Field(...)
    performed_by_user_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=50)
    note: Optional[str]=None
    performed_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutAlertTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    label: str = Field(..., max_length=100)
    color_hex: str = Field(..., max_length=7)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetImapAccountsIdQueryParams(BaseModel):
    """Query parameter validation for get_imap_accounts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteImapAccountsIdQueryParams(BaseModel):
    """Query parameter validation for delete_imap_accounts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMonitoredFoldersIdQueryParams(BaseModel):
    """Query parameter validation for get_monitored_folders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMonitoredFoldersIdQueryParams(BaseModel):
    """Query parameter validation for delete_monitored_folders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetImapSyncEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_imap_sync_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteImapSyncEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_imap_sync_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMailAlertTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_mail_alert_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMailAlertTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mail_alert_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMailAlertsIdQueryParams(BaseModel):
    """Query parameter validation for get_mail_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMailAlertsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mail_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAlertTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_alert_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAlertActionLogIdQueryParams(BaseModel):
    """Query parameter validation for get_alert_action_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAlertActionLogIdQueryParams(BaseModel):
    """Query parameter validation for delete_alert_action_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAlertTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_alert_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
