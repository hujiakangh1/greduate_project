from hashlib import sha1

from django.contrib.auth.hashers import make_password
from django.test import TestCase

from .models import UserInfo


def legacy_sha1(raw):
    """旧版本保存密码的方式：不加盐的 SHA1 十六进制串。"""
    return sha1(raw.encode('utf8')).hexdigest()


class PasswordStorageTest(TestCase):
    """注册时用 Django 的加盐哈希保存密码；旧的 SHA1 密码仍能登录，登录成功后自动升级。"""

    def register(self, name='alice', pwd='S3cret!pwd'):
        return self.client.post('/user/register_handle/', {
            'user_name': name, 'pwd': pwd, 'confirm_pwd': pwd, 'email': '%s@example.com' % name})

    def login(self, name, pwd):
        return self.client.post('/user/login_handle/', {'username': name, 'pwd': pwd})

    def test_field_fits_django_hash(self):
        field = UserInfo._meta.get_field('upwd')
        self.assertGreaterEqual(field.max_length, len(make_password('S3cret!pwd')))

    def test_register_does_not_store_sha1(self):
        self.register()
        stored = UserInfo.objects.get(uname='alice').upwd
        self.assertNotEqual(stored, legacy_sha1('S3cret!pwd'))
        self.assertNotIn('S3cret!pwd', stored)
        self.assertTrue(stored.startswith('pbkdf2_sha256$'))

    def test_same_password_different_hashes(self):
        self.register('alice', 'samepwd123')
        self.register('bob', 'samepwd123')
        self.assertNotEqual(UserInfo.objects.get(uname='alice').upwd,
                            UserInfo.objects.get(uname='bob').upwd)

    def test_registered_user_can_login(self):
        self.register()
        response = self.login('alice', 'S3cret!pwd')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.session['user_name'], 'alice')

    def test_registered_user_wrong_password(self):
        self.register()
        response = self.login('alice', 'wrong')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['error_pwd'], 1)
        self.assertNotIn('user_id', self.client.session)

    def test_legacy_sha1_user_can_login_and_is_upgraded(self):
        UserInfo.objects.create(uname='test1', upwd=legacy_sha1('123456'), uemail='test1@example.com')
        response = self.login('test1', '123456')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.session['user_name'], 'test1')
        stored = UserInfo.objects.get(uname='test1').upwd
        self.assertTrue(stored.startswith('pbkdf2_sha256$'))
        # 升级后仍能用原密码登录
        self.client.logout()
        self.assertEqual(self.login('test1', '123456').status_code, 302)

    def test_legacy_sha1_user_wrong_password_not_upgraded(self):
        UserInfo.objects.create(uname='test1', upwd=legacy_sha1('123456'), uemail='test1@example.com')
        response = self.login('test1', 'wrong')
        self.assertEqual(response.context['error_pwd'], 1)
        self.assertEqual(UserInfo.objects.get(uname='test1').upwd, legacy_sha1('123456'))
