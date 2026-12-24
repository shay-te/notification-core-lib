import random
import unittest

from notification_core_lib.data_layers.data.db.entities.notification import Notification
from tests.helpers.utils import sync_create_start_core_lib

FIRST_TITLE = 'first title'
SECOND_TITLE = 'second title'
FIRST_META_DATA = {'type': 1, 'details': {'email': 'dana@example.com'}}
SECOND_META_DATA = {'type': 2, 'name': 'Weekly Reminder'}
HEBREW_META_DATA = {'type': 2, 'name': '\u05d3\u05e0\u05d4'}
HEBREW_NAME = HEBREW_META_DATA['name']


class TestNotificationTitleFilter(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.notification_core_lib = sync_create_start_core_lib()

    def setUp(self):
        self.project_id = random.randint(2000, 1000000)
        self.user_id = random.randint(2000, 1000000)
        service = self.notification_core_lib.notification
        self.first = service.create(FIRST_TITLE, FIRST_META_DATA, self.project_id)
        self.second = service.create(SECOND_TITLE, SECOND_META_DATA, self.project_id)
        self.hebrew = service.create(SECOND_TITLE, HEBREW_META_DATA, self.project_id)

    def _filtered_ids(self, title: str, meta_data: dict = None) -> list:
        notifications = self.notification_core_lib.notification.all(title, meta_data, self.user_id, self.project_id, 0)
        return [notification[Notification.id.key] for notification in notifications]

    def test_the_text_matches_the_title_whatever_the_case(self):
        expected = [self.hebrew[Notification.id.key], self.second[Notification.id.key]]

        self.assertEqual(expected, self._filtered_ids('SECOND'))
        self.assertEqual(2, self.notification_core_lib.notification.get_count('SECOND', None, self.project_id))

    def test_the_text_matches_a_meta_data_value_at_any_level(self):
        self.assertEqual([self.first[Notification.id.key]], self._filtered_ids('DANA@example'))
        self.assertEqual([self.second[Notification.id.key]], self._filtered_ids('weekly reminder'))
        self.assertEqual(1, self.notification_core_lib.notification.get_count('weekly reminder', None, self.project_id))

    def test_a_hebrew_value_matches(self):
        self.assertEqual([self.hebrew[Notification.id.key]], self._filtered_ids(HEBREW_NAME))

    def test_the_text_is_matched_as_one_piece(self):
        self.assertEqual([], self._filtered_ids('reminder weekly'))

    def test_the_title_and_meta_data_filters_both_apply(self):
        self.assertEqual([self.first[Notification.id.key]], self._filtered_ids('dana@', {'type': 1}))
        self.assertEqual([], self._filtered_ids('dana@', {'type': 2}))
