import random
import unittest

from notification_core_lib.constants.core_lib_constants import TITLE_PARAMS_KEY
from notification_core_lib.data_layers.data.db.entities.notification import Notification
from tests.helpers.utils import sync_create_start_core_lib

REGISTERED_TITLE = 'titles.registered'
WORKFLOW_TITLE = 'titles.workflowStarted'
REGISTERED_META_DATA = {'type': 1, TITLE_PARAMS_KEY: {'user_email': 'dana@example.com'}}
WORKFLOW_META_DATA = {'type': 2, TITLE_PARAMS_KEY: {'name': 'Weekly Reminder'}}
# A value outside the title params never matches the title filter.
OTHER_VALUE_META_DATA = {'type': 2, 'content': 'weekly reminder'}


class TestNotificationTitleFilter(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.notification_core_lib = sync_create_start_core_lib()

    def setUp(self):
        self.project_id = random.randint(2000, 1000000)
        self.user_id = random.randint(2000, 1000000)
        service = self.notification_core_lib.notification
        self.registered = service.create(REGISTERED_TITLE, REGISTERED_META_DATA, self.project_id)
        self.workflow = service.create(WORKFLOW_TITLE, WORKFLOW_META_DATA, self.project_id)
        self.other_value = service.create(WORKFLOW_TITLE, OTHER_VALUE_META_DATA, self.project_id)

    def _filtered_ids(self, title: str, meta_data: dict = None) -> list:
        notifications = self.notification_core_lib.notification.all(title, meta_data, self.user_id, self.project_id, 0)
        return [notification[Notification.id.key] for notification in notifications]

    def test_the_text_matches_a_title_param_whatever_the_case(self):
        self.assertEqual([self.workflow[Notification.id.key]], self._filtered_ids('weekly REMINDER'))
        self.assertEqual(1, self.notification_core_lib.notification.get_count('weekly REMINDER', None, self.project_id))

    def test_the_text_matches_the_stored_title(self):
        expected = [self.other_value[Notification.id.key], self.workflow[Notification.id.key]]

        self.assertEqual(expected, self._filtered_ids('WORKFLOW'))
        self.assertEqual(2, self.notification_core_lib.notification.get_count('WORKFLOW', None, self.project_id))

    def test_the_text_is_matched_as_one_piece(self):
        self.assertEqual([], self._filtered_ids('reminder weekly'))

    def test_a_title_params_key_name_is_not_searched(self):
        self.assertEqual([], self._filtered_ids('user_email'))

    def test_title_and_type_filters_both_apply(self):
        self.assertEqual([self.registered[Notification.id.key]], self._filtered_ids('dana@', {'type': 1}))
        self.assertEqual([], self._filtered_ids('dana@', {'type': 2}))
