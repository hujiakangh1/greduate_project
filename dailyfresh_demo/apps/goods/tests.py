from django.test import TestCase

from cart.models import CartInfo
from user.models import UserInfo
from .models import GoodsInfo, TypeInfo


class GuestAccessTest(TestCase):
    """未登录用户也能访问商品列表页和搜索页；登录用户能看到购物车数量。"""

    @classmethod
    def setUpTestData(cls):
        cls.typeinfo = TypeInfo.objects.create(ttitle='水果')
        cls.goods = GoodsInfo.objects.create(
            gtitle='苹果', gprice='9.90', gjianjie='新鲜苹果', gkucun=100, gtype=cls.typeinfo)
        cls.user = UserInfo.objects.create(uname='test1', upwd='x', uemail='test1@example.com')
        CartInfo.objects.create(user=cls.user, goods=cls.goods, count=2)

    def login(self):
        session = self.client.session
        session['user_id'] = self.user.id
        session['user_name'] = self.user.uname
        session.save()

    def test_list_page_as_guest(self):
        response = self.client.get('/list%d_1_1/' % self.typeinfo.id)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['guest_cart'], 0)
        self.assertEqual(response.context['cart_num'], 0)
        self.assertContains(response, '苹果')

    def test_list_page_logged_in(self):
        self.login()
        response = self.client.get('/list%d_1_1/' % self.typeinfo.id)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['guest_cart'], 1)
        self.assertEqual(response.context['cart_num'], 1)

    def test_search_page_as_guest(self):
        response = self.client.get('/search/', {'q': '苹果'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['guest_cart'], 0)
        self.assertContains(response, '苹果')

    def test_search_page_logged_in(self):
        self.login()
        response = self.client.get('/search/', {'q': '苹果'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['cart_num'], 1)
