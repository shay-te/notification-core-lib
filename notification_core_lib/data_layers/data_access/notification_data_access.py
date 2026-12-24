import logging
from datetime import datetime

from core_lib.connection.sql_alchemy_connection_factory import SqlAlchemyConnectionFactory
from sqlalchemy import cast, case, and_, or_, Text
from sqlalchemy.dialects.postgresql import JSONB

from core_lib.data_layers.data_access.db.crud.crud_soft_data_access import CRUDSoftDeleteDataAccess
from notification_core_lib.data_layers.data.db.entities.notification import Notification
from notification_core_lib.data_layers.data.db.entities.user_notification import UserNotification


class NotificationDataAccess(CRUDSoftDeleteDataAccess):

    def __init__(self, db: SqlAlchemyConnectionFactory):
        super().__init__(Notification, db)
        self.logger = logging.getLogger(self.__class__.__name__)
        self._db = db

    def all(self, title: str, meta_data: dict, user_id: int, project_id: int, start_row: int, result_per_page: int):
        with self._db.get() as session:
            query = session.query(
                *list(Notification.__table__.columns),
                case(
                    (Notification.id > UserNotification.notification_id, False),
                    else_=True
                ).label('is_read')
            ).outerjoin(
                UserNotification,
                and_(
                    UserNotification.user_id == user_id,
                    UserNotification.notification_id.isnot(None)
                )
            ).filter(Notification.project_id == project_id)
            query = self._build_filters_query(query, title, meta_data)
            return query.order_by(Notification.id.desc()).offset(start_row).limit(result_per_page).all()

    def get_count(self, title: str, meta_data: dict, project_id: int):
        with self._db.get() as session:
            query = session.query(Notification).filter(Notification.project_id == project_id)
            query = self._build_filters_query(query, title, meta_data)
            return query.count()

    def get_unread_count(self, user_id: int, project_id: int):
        with self._db.get() as session:
            return session.query(Notification).join(
                UserNotification, UserNotification.user_id == user_id
            ).filter(
                Notification.project_id == project_id,
                Notification.id > UserNotification.notification_id
            ).count()

    def delete_by_project_id(self, project_id: int):
        with self._db.get() as session:
            session.query(UserNotification).filter(
                UserNotification.notification_id.in_(
                    session.query(Notification.id).filter(Notification.project_id == project_id)
                )
            ).delete(synchronize_session=False)
            session.query(Notification).filter(
                Notification.project_id == project_id, Notification.deleted_at.is_(None)
            ).update({Notification.deleted_at.key: datetime.utcnow()}, synchronize_session=False)

    # `title` is searched in the title and in the whole `meta_data`, read as JSONB: JSON text keeps non-English letters escaped.
    def _build_filters_query(self, query, title: str, meta_data: dict):
        if title:
            meta_data_text = cast(cast(Notification.meta_data, JSONB), Text)
            query = query.filter(or_(Notification.title.ilike(f'%{title}%'), meta_data_text.ilike(f'%{title}%')))
        if meta_data:
            query = query.filter(cast(Notification.meta_data, JSONB).contains(meta_data))

        return query
