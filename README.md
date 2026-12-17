# 天天生鲜（dailyfresh）—— 基于 Django 的生鲜电商网站

本项目是一个毕业设计项目：用 Python + Django 实现的 B2C 生鲜商城。前台提供商品浏览、搜索、购物车、下单和用户中心等功能；后台用 xadmin 管理用户、商品、轮播图、广告和订单。

## 技术栈

| 类别 | 选型 |
| --- | --- |
| 语言 | Python 3.7 |
| Web 框架 | Django 2.1.4 |
| 数据库 | MySQL 5.7 / 8.0（驱动：mysqlclient、PyMySQL） |
| 后台管理 | xadmin（放在 `extra_apps/` 中）+ django-crispy-forms + django-import-export |
| 富文本编辑 | DjangoUeditor（用于编辑商品详情） |
| 图片处理 | Pillow、django-stdimage（自动生成缩略图） |
| 前端 | Django 模板 + jQuery 1.12.4 + jquery.cookie |

## 功能模块

项目的业务代码在 `dailyfresh_demo/apps/` 下，共 4 个 Django 应用：

### 1. 用户模块 `user`
- **注册**：两次密码校验，用 Ajax（`/user/register_exist/`）检查用户名是否已存在，密码用 SHA1 加密后保存。
- **登录 / 登出**：基于 Session 保存登录状态；支持“记住用户名”（Cookie）；登录后自动回到登录前访问的页面。
- **登录校验装饰器**（`login_dec.py`）：未登录时跳转到登录页，并把原地址记在 Cookie 中。
- **用户中心**：显示个人信息、最近浏览的商品（最多保留 5 条）、分页的历史订单，以及收货地址的维护。
- **运营内容模型**：首页轮播图 `Banner`、侧边广告 `Advert`。

### 2. 商品模块 `goods`
- **首页**：轮播图，以及各分类的“最新 4 件”和“最热 4 件”（按点击量）商品。
- **商品列表**：按分类分页显示，支持按最新、价格、人气三种方式排序（`/list<类别>_<页码>_<排序>/`）。
- **商品详情**：每访问一次点击量加 1，同时记录登录用户的浏览历史，并推荐同类新品。
- **商品搜索**：按标题、简介、详情模糊匹配，结果分页显示。
- 商品分类 `TypeInfo` 和商品 `GoodsInfo` 都有 `isDelete` 字段，用于逻辑删除。

### 3. 购物车模块 `cart`
- 加入购物车（同一商品已存在时累加数量）、修改数量、删除商品。
- 用 Ajax 接口返回 JSON，实时更新页头的购物车数量。

### 4. 订单模块 `order`
- **确认订单页**：汇总所选购物车商品，计算商品总价并加上运费（固定 10 元）。
- **提交订单**：在数据库事务（`transaction.atomic` + savepoint）中依次完成：
  1. 创建订单（订单号 = 下单时间 + 用户 ID）；
  2. 逐件校验库存；
  3. 生成订单明细；
  4. 扣减库存；
  5. 清空对应的购物车项。

  任一步失败或库存不足时整体回滚。
- 在线支付、物流信息尚未实现（`pay` 视图是空的）。

### 后台管理（xadmin）
访问 `/xadmin/`，站点名为“天天生鲜后台管理站”，菜单分为三组：
- **用户管理**：用户信息、浏览记录、轮播图、侧边广告
- **商品管理**：商品信息（支持列表内直接编辑库存、价格等，详情用 UEditor 富文本编辑）、商品类别
- **订单管理**：订单列表、订单详情、购物车

## 数据模型概览

```
TypeInfo（商品分类） 1 ──< GoodsInfo（商品）
UserInfo（用户） 1 ──< CartInfo（购物车） >── 1 GoodsInfo
UserInfo 1 ──< OrderInfo（订单） 1 ──< OrderDetailInfo（订单明细） >── 1 GoodsInfo
UserInfo 1 ──< GoodsBrowser（浏览记录） >── 1 GoodsInfo
TypeInfo 1 ──< Advert（侧边广告）
Banner（轮播图）
```

## 目录结构

```
greduate_project/
├── 部署.docx                  # 部署说明文档
├── venv/                      # Windows 下的 Python 3.7 虚拟环境
└── dailyfresh_demo/           # Django 项目根目录
    ├── manage.py
    ├── requirements.txt       # 依赖列表
    ├── dailyfresh.sql         # 数据库导出（含演示数据）
    ├── dailyfresh/            # 项目配置：settings.py / urls.py / wsgi.py
    ├── apps/                  # 业务应用：user / goods / cart / order
    ├── extra_apps/            # 第三方源码：xadmin、DjangoUeditor
    ├── templates/             # 页面模板（goods / user / cart / order）
    ├── static/                # CSS、JS、图片
    └── media/                 # 上传的商品图片、头像、轮播图等
```

## 主要路由

| 路径 | 说明 |
| --- | --- |
| `/` | 首页 |
| `/list<tid>_<page>_<sort>/` | 商品分类列表 |
| `/<gid>/` | 商品详情 |
| `/search/?q=关键词` | 商品搜索 |
| `/user/register/`、`/user/login/`、`/user/logout/` | 注册、登录、登出 |
| `/user/info/`、`/user/order/<页码>`、`/user/site/` | 用户中心：个人信息、订单、收货地址 |
| `/cart/`、`/cart/add<gid>_<count>/`、`/cart/edit<id>_<count>/`、`/cart/delete<id>/` | 购物车 |
| `/order/`、`/order/push/` | 确认订单、提交订单 |
| `/xadmin/` | 后台管理 |

## 快速开始

环境要求：Python 3.7、MySQL 5.7 及以上。

1. 安装依赖：

   ```bash
   cd dailyfresh_demo
   pip install -r requirements.txt
   ```

2. 创建数据库和用户（与 `settings.py` 的默认配置一致）：

   ```sql
   CREATE DATABASE dailyfresh DEFAULT CHARACTER SET utf8 COLLATE utf8_general_ci;
   CREATE USER 'dailyfresh'@'%' IDENTIFIED WITH mysql_native_password BY '123456';
   GRANT ALL PRIVILEGES ON dailyfresh.* TO 'dailyfresh'@'%';
   FLUSH PRIVILEGES;
   ```

   如果数据库地址或账号不同，请修改 `dailyfresh/settings.py` 中的 `DATABASES`。

3. 建表并导入演示数据：

   ```bash
   python manage.py makemigrations
   python manage.py migrate
   mysql -u dailyfresh -p dailyfresh < dailyfresh.sql
   ```

4. 启动服务：

   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

5. 访问：
   - 前台：<http://localhost:8000>（演示用户 `test1 / 123456`，也可以自己注册）
   - 后台：<http://localhost:8000/xadmin>（管理员 `admin / 123456`）

   演示账号来自 `部署.docx`，以导入的 `dailyfresh.sql` 中的实际数据为准。

> **兼容性提示**：xadmin 与 Django 2.1 搭配时，后台添加商品可能会报错。按 `部署.docx` 的说明，需要注释掉虚拟环境中 `django/forms/boundfield.py` 里 `widget.render(...)` 调用的 `renderer=self.form.renderer` 参数。

## 说明与不足

- 这是教学 / 毕业设计项目，`settings.py` 中开启了 `DEBUG = True`，`SECRET_KEY` 和数据库密码直接写在代码里，不适合直接用于生产环境。
- 用户密码用不加盐的 SHA1 存储，安全性较弱；可以改用 Django 自带的 `make_password` / `check_password`。
- 首页默认数据库中至少有 4 个商品分类；商品列表页和搜索页直接读取 `session['user_id']`，未登录访问时会报错，需要先登录。
- 在线支付和物流跟踪尚未实现。
