from core_lib.data_layers.service.service import Service
from core_lib.data_transform.result_to_dict import ResultToDict, result_to_dict
from core_lib.observer.observer_decorator import Observe
from notification_core_lib.constants.core_lib_constants import DEFAULT_PROJECT_ID, NOTIFICATION_CORE_LIB_NAME, \
    PER_PAGE_NOTIFICATIONS

from notification_core_lib.data_layers.data.db.entities.notification import Notification
from notification_core_lib.data_layers.data.db.entities.user_notification import UserNotification
from notification_core_lib.data_layers.data_access.notification_data_access import NotificationDataAccess
from notification_core_lib.data_layers.service.user_notification_service import UserNotificationService
from notification_core_lib.observer.notification_observer_listener import NotificationObserverListener


class NotificationService(Service):

    def __init__(self,
                 notification_data_access: NotificationDataAccess,
                 user_notification_service: UserNotificationService):
        self._notification_data_access = notification_data_access
        self._user_notification_service = user_notification_service

    def create(self, title, meta_data: dict, project_id: int = DEFAULT_PROJECT_ID):
        notification = result_to_dict(self._notification_data_access.create({
            Notification.title.key: title,
            Notification.meta_data.key: meta_data,
            Notification.project_id.key: project_id
        }))
        self._fire_on_create(notification)
        return notification

    @Observe(event_key=NotificationObserverListener.EVENT_NOTIFICATION_CREATED, observer_name=NOTIFICATION_CORE_LIB_NAME)
    def _fire_on_create(self, notification: dict):
        pass

    @ResultToDict()
    def all(self, title: str = None, meta_data: dict = None, user_id: int = None, project_id: int = DEFAULT_PROJECT_ID, start_row: int = 0, titles: dict = None):
        return self._notification_data_access.all(title, meta_data, user_id, project_id, start_row, PER_PAGE_NOTIFICATIONS, titles)

    @ResultToDict()
    def get_count(self, title: str = None, meta_data: dict = None, project_id: int = DEFAULT_PROJECT_ID, titles: dict = None):
        return self._notification_data_access.get_count(title, meta_data, project_id, titles)

    # The notifications newer than the newest one the user read, as `all` marks them. Uncached: every new
    # notification changes the count of every user of its project.
    @ResultToDict()
    def get_unread_count(self, user_id: int, project_id: int = DEFAULT_PROJECT_ID):
        return self._notification_data_access.get_unread_count(user_id, project_id)

    def delete_by_project_id(self, project_id: int):
        self._notification_data_access.delete_by_project_id(project_id)

    def read(self, user_id: int, notification_id: int):
        last_read_notification = self._user_notification_service.get_by_user(user_id)
        if last_read_notification:
            if last_read_notification[UserNotification.notification_id.key] < notification_id:
                self._user_notification_service.update(last_read_notification[UserNotification.id.key], notification_id)
        else:
            self._user_notification_service.create(user_id, notification_id)
