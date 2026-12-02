import random
import unittest

from notification_core_lib.constants.core_lib_constants import PER_PAGE_NOTIFICATIONS
from notification_core_lib.data_layers.data.db.entities.notification import Notification
from tests.helpers.utils import sync_create_start_core_lib

NOTIFICATION_TITLE = 'acme widget shipped'
NOTIFICATION_META_DATA = {'type': 1}
OTHER_NOTIFICATION_META_DATA = {'type': 2}
# More unread notifications than one page of `all` holds.
MORE_THAN_A_PAGE = PER_PAGE_NOTIFICATIONS + 5


class TestNotificationUnreadCount(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.notification_core_lib = sync_create_start_core_lib()

    def _create_notifications(self, project_id: int, count: int, meta_data: dict = None) -> list:
        notifications = []
        for position in range(count):
            notifications.append(self.notification_core_lib.notification.create(
                f'{NOTIFICATION_TITLE} {position}', meta_data or NOTIFICATION_META_DATA, project_id))
        return notifications

    def _read_newest(self, user_id: int, project_id: int):
        newest_notification = self._create_notifications(project_id, 1)[0]
        self.notification_core_lib.notification.read(user_id, newest_notification[Notification.id.key])

    def test_counts_the_notifications_after_the_newest_one_read(self):
        project_id = random.randint(2000, 1000000)
        user_id = random.randint(2000, 1000000)
        self._read_newest(user_id, project_id)
        self.assertEqual(0, self.notification_core_lib.notification.get_unread_count(user_id, project_id))

        created = self._create_notifications(project_id, 3)
        self.assertEqual(3, self.notification_core_lib.notification.get_unread_count(user_id, project_id))

        self.notification_core_lib.notification.read(user_id, created[1][Notification.id.key])
        self.assertEqual(1, self.notification_core_lib.notification.get_unread_count(user_id, project_id))

        self.notification_core_lib.notification.read(user_id, created[2][Notification.id.key])
        self.assertEqual(0, self.notification_core_lib.notification.get_unread_count(user_id, project_id))

    def test_reading_an_older_notification_keeps_the_count(self):
        project_id = random.randint(2000, 1000000)
        user_id = random.randint(2000, 1000000)
        older_notification = self._create_notifications(project_id, 1)[0]
        self._read_newest(user_id, project_id)
        self._create_notifications(project_id, 2)

        self.notification_core_lib.notification.read(user_id, older_notification[Notification.id.key])

        self.assertEqual(2, self.notification_core_lib.notification.get_unread_count(user_id, project_id))

    def test_counts_every_unread_notification_past_one_page(self):
        project_id = random.randint(2000, 1000000)
        user_id = random.randint(2000, 1000000)
        self._read_newest(user_id, project_id)
        self._create_notifications(project_id, MORE_THAN_A_PAGE)

        page = self.notification_core_lib.notification.all(None, {}, user_id, project_id)

        self.assertEqual(PER_PAGE_NOTIFICATIONS, len(page))
        self.assertEqual(MORE_THAN_A_PAGE, self.notification_core_lib.notification.get_unread_count(user_id, project_id))

    def test_counts_only_the_project_asked_for(self):
        project_id = random.randint(2000, 1000000)
        other_project_id = project_id + 1
        user_id = random.randint(2000, 1000000)
        self._read_newest(user_id, project_id)
        self._create_notifications(other_project_id, 2)
        self._create_notifications(project_id, 1)

        self.assertEqual(1, self.notification_core_lib.notification.get_unread_count(user_id, project_id))
        self.assertEqual(2, self.notification_core_lib.notification.get_unread_count(user_id, other_project_id))

    def test_counts_every_type_whatever_a_page_filters_on(self):
        project_id = random.randint(2000, 1000000)
        user_id = random.randint(2000, 1000000)
        self._read_newest(user_id, project_id)
        self._create_notifications(project_id, 2, NOTIFICATION_META_DATA)
        self._create_notifications(project_id, 3, OTHER_NOTIFICATION_META_DATA)

        self.assertEqual(3, self.notification_core_lib.notification.get_count(None, OTHER_NOTIFICATION_META_DATA, project_id))
        self.assertEqual(5, self.notification_core_lib.notification.get_unread_count(user_id, project_id))

    def test_another_user_reading_leaves_the_count(self):
        project_id = random.randint(2000, 1000000)
        user_id = random.randint(2000, 1000000)
        other_user_id = user_id + 1
        self._read_newest(user_id, project_id)
        created = self._create_notifications(project_id, 2)

        self.notification_core_lib.notification.read(other_user_id, created[1][Notification.id.key])

        self.assertEqual(2, self.notification_core_lib.notification.get_unread_count(user_id, project_id))
        self.assertEqual(0, self.notification_core_lib.notification.get_unread_count(other_user_id, project_id))

    def test_a_user_who_never_read_has_none_unread(self):
        # No read marker: `all` reads every row as read for them, and the count agrees.
        project_id = random.randint(2000, 1000000)
        user_id = random.randint(2000, 1000000)
        self._create_notifications(project_id, 2)

        self.assertEqual(0, self.notification_core_lib.notification.get_unread_count(user_id, project_id))
