import random
import unittest

from notification_core_lib.constants.core_lib_constants import TITLE_PARAMS_KEY
from notification_core_lib.data_layers.data.db.entities.notification import Notification
from tests.helpers.utils import sync_create_start_core_lib

REGISTERED_TITLE = 'titles.registered'
WORKFLOW_TITLE = 'titles.workflowStarted'
FAILED_TITLE = 'titles.workflowFailed'
REGISTERED_META_DATA = {'type': 1, TITLE_PARAMS_KEY: {'user_email': 'dana@example.com'}}
WORKFLOW_META_DATA = {'type': 2, TITLE_PARAMS_KEY: {'name': 'Weekly Reminder'}}
# A value outside the title params never matches the title filter.
OTHER_VALUE_META_DATA = {'type': 2, 'content': 'weekly reminder'}
# A name the title shows whole, stored in two values.
SPLIT_NAME_META_DATA = {'type': 3, TITLE_PARAMS_KEY: {'first_name': 'Dana', 'last_name': 'Levi'}}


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
        self.split_name = service.create(FAILED_TITLE, SPLIT_NAME_META_DATA, self.project_id)

    def _filtered_ids(self, title: str, titles: dict = None, meta_data: dict = None) -> list:
        notifications = self.notification_core_lib.notification.all(title, meta_data, self.user_id, self.project_id, 0, titles)
        return [notification[Notification.id.key] for notification in notifications]

    def test_words_match_the_title_params_whatever_the_case(self):
        self.assertEqual([self.workflow[Notification.id.key]], self._filtered_ids('weekly REMINDER', {}))
        self.assertEqual(1, self.notification_core_lib.notification.get_count('weekly REMINDER', None, self.project_id, {}))

    def test_without_titles_a_word_matches_the_stored_title(self):
        self.assertEqual([self.registered[Notification.id.key]], self._filtered_ids('registered'))

    def test_a_word_matches_the_titles_sent_for_it(self):
        expected = [self.other_value[Notification.id.key], self.workflow[Notification.id.key]]

        self.assertEqual(expected, self._filtered_ids('started', {'started': [WORKFLOW_TITLE]}))

    def test_title_words_and_values_together_match_one_row(self):
        titles = {'workflow': [WORKFLOW_TITLE, FAILED_TITLE], 'weekly': [], 'reminder': []}

        self.assertEqual([self.workflow[Notification.id.key]], self._filtered_ids('workflow weekly reminder', titles))
        self.assertEqual(1, self.notification_core_lib.notification.get_count('workflow weekly reminder', None, self.project_id, titles))

    def test_every_word_must_match(self):
        self.assertEqual([], self._filtered_ids('weekly nobody', {'weekly': [], 'nobody': []}))

    def test_with_titles_the_stored_title_is_not_searched(self):
        self.assertEqual([], self._filtered_ids('titles', {'titles': []}))
        self.assertEqual([], self._filtered_ids('registered', {'registered': []}))

    def test_a_title_params_key_name_is_not_searched(self):
        self.assertEqual([], self._filtered_ids('email', {}))
        self.assertEqual([], self._filtered_ids('last_name', {}))

    def test_a_name_split_over_two_values_matches_whole(self):
        self.assertEqual([self.split_name[Notification.id.key]], self._filtered_ids('Dana Levi', {}))

    def test_title_and_type_filters_both_apply(self):
        self.assertEqual([], self._filtered_ids('dana@', {}, {'type': 2}))
