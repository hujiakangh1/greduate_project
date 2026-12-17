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


class IndexTypeCountTest(TestCase):
    """首页按实际分类数量显示板块，分类不足 4 个时不报错，超过 4 个只显示前 4 个。"""

    def make_types(self, n):
        types = []
        for i in range(n):
            t = TypeInfo.objects.create(ttitle='分类%d' % i)
            GoodsInfo.objects.create(
                gtitle='商品%d' % i, gprice='1.00', gjianjie='简介', gkucun=10, gtype=t)
            types.append(t)
        return types

    def test_no_types(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['sections']), 0)

    def test_fewer_than_four_types(self):
        types = self.make_types(2)
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['sections']), 2)
        for t in types:
            self.assertContains(response, 'id="model0%d"' % t.id)
            self.assertContains(response, '/list%d_1_1/' % t.id)
        self.assertContains(response, '商品1')

    def test_more_than_four_types(self):
        types = self.make_types(5)
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['sections']), 4)
        self.assertNotContains(response, 'id="model0%d"' % types[4].id)

    def test_section_contents(self):
        t = self.make_types(1)[0]
        hot = GoodsInfo.objects.create(
            gtitle='热门商品', gprice='2.00', gjianjie='简介', gkucun=10, gtype=t, gclick=999)
        section = self.client.get('/').context['sections'][0]
        self.assertEqual(section['type'], t)
        self.assertEqual(list(section['new']), [hot, GoodsInfo.objects.get(gtitle='商品0')])
        self.assertEqual(section['hot'][0], hot)
