# -*- coding: utf-8 -*-
from django.urls import reverse
from django.utils import translation
from rest_framework.test import APISimpleTestCase

from .models import Account


class TestPrivilegeMessages(APISimpleTestCase):
    def test_message_follows_accept_language(self):
        self.client.force_authenticate(user=Account(is_superuser=False))
        cases = (
            (self.client.put, "auth:userinfo", "only super user can change password"),
            (self.client.post, "auth:userinfo", "only super user can add user"),
            (self.client.delete, "auth:userinfo", "only super user can delete"),
            (
                self.client.post,
                "auth:permanent_token",
                "only super user can change token",
            ),
            (
                self.client.post,
                "auth:api_invoke_rule",
                "only super user can change invoke rule",
            ),
            (self.client.delete, "order", "only super user can delete"),
        )
        for method, route, msgid in cases:
            url = reverse(route, args=("",))
            with translation.override("zh-hans"):
                chinese = translation.gettext(msgid)
            self.assertNotEqual(chinese, msgid)
            for language, expected in (
                ("zh-Hans", chinese),
                ("en-US", msgid),
                ("zh-CN", chinese),
            ):
                with self.subTest(
                    route=route, method=method.__name__, language=language
                ):
                    response = method(url, HTTP_ACCEPT_LANGUAGE=language)
                    self.assertEqual(response.json(), {"status": -1, "msg": expected})
