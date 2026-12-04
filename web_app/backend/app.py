import os
import sys
import hashlib
import uuid
import json
import time
import requests
from datetime import datetime, timedelta
from functools import wraps

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

from flask import Flask, request, jsonify, send_from_directory
from markupsafe import escape
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
from werkzeug.utils import secure_filename

from config import (
    BASE_DIR, UPLOAD_FOLDER, JWT_SECRET_KEY,
    JWT_ACCESS_TOKEN_EXPIRES, WEATHER_API_KEY, WEATHER_API_URL
)
from database import get_db_connection, init_db
from alipay_pay import build_payment_url, verify_sign, parse_notify_params

app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(seconds=JWT_ACCESS_TOKEN_EXPIRES)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# 跨域白名单：默认只放行本地前端（3000 开发端口 / 8088 Tomcat 端口）
# 需要别的来源时用环境变量覆盖：CORS_ORIGINS=http://a.com,http://b.com
CORS_ORIGINS = [o.strip() for o in os.environ.get(
    'CORS_ORIGINS',
    'http://localhost:3000,http://127.0.0.1:3000,http://localhost:8088,http://127.0.0.1:8088'
).split(',') if o.strip()]
CORS(app, resources={r"/api/*": {"origins": CORS_ORIGINS}})
jwt = JWTManager(app)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = get_jwt_identity()
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT role FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        if not row or row[0] not in ('admin', 'super_admin'):
            return jsonify({'error': '权限不足'}), 403
        return fn(*args, **kwargs)
    return wrapper


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


@app.route('/', methods=['GET'])
def index():
    return jsonify({
        'service': '校园二手交易平台 API',
        'version': '1.0',
        'status': 'running',
        'endpoints': {
            'register': 'POST /api/register',
            'login': 'POST /api/login',
            'categories': 'GET /api/categories',
            'products': 'GET /api/products',
            'weather': 'GET /api/weather',
        },
        'frontend': 'http://localhost:3000 (开发模式) 或 http://localhost:8088 (Tomcat)',
    })


@app.route('/api/init-db', methods=['POST'])
def api_init_db():
    # 默认关闭：避免任何人在未授权的情况下通过一个 POST 重建/初始化数据库。
    # 需要时在服务器上设 ALLOW_INIT_DB=1，或直接执行 python database.py
    if os.environ.get('ALLOW_INIT_DB') != '1':
        return jsonify({'error': '该接口已关闭，请在服务器上执行 python database.py'}), 403
    try:
        init_db()
        return jsonify({'message': '数据库初始化成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route('/api/weather', methods=['GET'])
def get_weather():
    try:
        lat = request.args.get('lat', '39.9042')
        lon = request.args.get('lon', '116.4074')
        url = f"{WEATHER_API_URL}?lat={lat}&lon={lon}&appid={WEATHER_API_KEY}&units=metric&lang=zh_cn"
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            return jsonify(resp.json())
        return jsonify({'temp': 22, 'description': '晴天', 'icon': '01d', 'name': '校园'})
    except Exception:
        return jsonify({'temp': 22, 'description': '晴天', 'icon': '01d', 'name': '校园'})


@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    student_id = data.get('student_id', '').strip()
    phone = data.get('phone', '').strip()
    email = data.get('email', '').strip()

    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        conn.close()
        return jsonify({'error': '用户名已存在'}), 400

    if phone:
        cursor.execute("SELECT id FROM users WHERE phone = ?", (phone,))
        if cursor.fetchone():
            conn.close()
            return jsonify({'error': '手机号已被注册'}), 400

    if email:
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            conn.close()
            return jsonify({'error': '邮箱已被注册'}), 400

    if student_id:
        cursor.execute("SELECT id FROM users WHERE student_id = ?", (student_id,))
        if cursor.fetchone():
            conn.close()
            return jsonify({'error': '学号已被注册'}), 400

    try:
        cursor.execute(
            "INSERT INTO users (username, student_id, phone, email, password_hash) VALUES (?, ?, ?, ?, ?)",
            (username, student_id or None, phone or None, email or None, hash_password(password))
        )
        conn.commit()
        user_id = cursor.execute("SELECT @@IDENTITY").fetchone()[0]
        conn.close()
        return jsonify({'message': '注册成功', 'id': user_id}), 201
    except Exception as e:
        conn.rollback()
        conn.close()
        return jsonify({'error': f'注册失败: {str(e)}'}), 500


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    credential = data.get('credential', '').strip()
    password = data.get('password', '')

    if not credential or not password:
        return jsonify({'error': '请输入登录凭据和密码'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    row = None
    by_id = False
    try:
        uid = int(credential)
        cursor.execute(
            "SELECT id, username, role, credit_score, is_banned, password_hash FROM users WHERE id = ?",
            (uid,)
        )
        row = cursor.fetchone()
        by_id = True
    except ValueError:
        pass

    if not row:
        cursor.execute(
            "SELECT id, username, role, credit_score, is_banned, password_hash FROM users WHERE username = ? OR phone = ? OR email = ? OR student_id = ?",
            (credential, credential, credential, credential)
        )
        row = cursor.fetchone()

    conn.close()

    if not row or row[5] != hash_password(password):
        return jsonify({'error': '登录凭据或密码错误'}), 401
    if row[4]:
        return jsonify({'error': '您的账号已被封禁，请联系管理员'}), 403

    token = create_access_token(identity=str(row[0]))
    return jsonify({
        'token': token,
        'user': {
            'id': row[0],
            'username': row[1],
            'role': row[2],
            'credit_score': row[3]
        }
    })


@app.route('/api/user/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, student_id, phone, email, role, credit_score, avatar, signature, gender, birthday, address, created_at FROM users WHERE id = ?",
        (user_id,)
    )
    row = cursor.fetchone()
    conn.close()
    if not row:
        return jsonify({'error': '用户不存在'}), 404
    return jsonify({
        'id': row[0], 'username': row[1], 'student_id': row[2],
        'phone': row[3], 'email': row[4], 'role': row[5],
        'credit_score': row[6], 'avatar': row[7],
        'signature': row[8], 'gender': row[9],
        'birthday': str(row[10]) if row[10] else None,
        'address': row[11],
        'created_at': str(row[12]) if row[12] else None
    })


@app.route('/api/users/<int:user_id>/profile', methods=['GET'])
def get_user_public_profile(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, student_id, role, credit_score, avatar, signature, gender, birthday, address, created_at FROM users WHERE id = ?",
        (user_id,)
    )
    row = cursor.fetchone()
    conn.close()
    if not row:
        return jsonify({'error': '用户不存在'}), 404
    return jsonify({
        'id': row[0], 'username': row[1], 'student_id': row[2],
        'role': row[3], 'credit_score': row[4], 'avatar': row[5],
        'signature': row[6], 'gender': row[7],
        'birthday': str(row[8]) if row[8] else None,
        'address': row[9],
        'created_at': str(row[10]) if row[10] else None
    })


@app.route('/api/categories', methods=['GET'])
def get_categories():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, icon FROM categories")
    rows = cursor.fetchall()
    conn.close()
    return jsonify([{'id': r[0], 'name': r[1], 'icon': r[2]} for r in rows])


@app.route('/api/products', methods=['GET'])
def get_products():
    category_id = request.args.get('category_id', type=int)
    keyword = request.args.get('keyword', '')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    condition = request.args.get('condition', '')
    sort_by = request.args.get('sort_by', 'created_at')
    order = request.args.get('order', 'desc')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 12, type=int)

    conn = get_db_connection()
    cursor = conn.cursor()

    query = """SELECT p.id, p.title, p.price, p.original_price, p.condition, p.location,
               p.status, p.view_count, p.created_at, u.username, u.credit_score,
               u.id as seller_id, c.id as cat_id, c.name as cat_name
               FROM products p
               JOIN users u ON p.seller_id = u.id
               LEFT JOIN categories c ON p.category_id = c.id
               WHERE p.status = 'active'"""
    params = []

    if category_id:
        query += " AND p.category_id = ?"
        params.append(category_id)
    if keyword:
        query += " AND (p.title LIKE ? OR p.description LIKE ?)"
        params.extend([f'%{keyword}%', f'%{keyword}%'])
    if min_price is not None:
        query += " AND p.price >= ?"
        params.append(min_price)
    if max_price is not None:
        query += " AND p.price <= ?"
        params.append(max_price)
    if condition:
        query += " AND p.condition = ?"
        params.append(condition)

    allowed_sort = {'created_at': 'p.created_at', 'price': 'p.price', 'view_count': 'p.view_count', 'credit_score': 'u.credit_score'}
    sort_col = allowed_sort.get(sort_by, 'p.created_at')
    order_dir = 'DESC' if order == 'desc' else 'ASC'
    query += f" ORDER BY {sort_col} {order_dir}"

    query += " OFFSET ? ROWS FETCH NEXT ? ROWS ONLY"
    params.extend([(page - 1) * page_size, page_size])

    cursor.execute(query, params)
    rows = cursor.fetchall()

    count_query = """SELECT COUNT(*) FROM products p
                     JOIN users u ON p.seller_id = u.id
                     LEFT JOIN categories c ON p.category_id = c.id
                     WHERE p.status = 'active'"""
    count_params = []
    if category_id:
        count_query += " AND p.category_id = ?"
        count_params.append(category_id)
    if keyword:
        count_query += " AND (p.title LIKE ? OR p.description LIKE ?)"
        count_params.extend([f'%{keyword}%', f'%{keyword}%'])
    if min_price is not None:
        count_query += " AND p.price >= ?"
        count_params.append(min_price)
    if max_price is not None:
        count_query += " AND p.price <= ?"
        count_params.append(max_price)
    if condition:
        count_query += " AND p.condition = ?"
        count_params.append(condition)

    cursor.execute(count_query, count_params)
    total = cursor.fetchone()[0]

    products = []
    for r in rows:
        pid = r[0]
        cursor.execute("SELECT image_path FROM product_images WHERE product_id = ? AND is_primary = 1", (pid,))
        img_row = cursor.fetchone()
        if not img_row:
            cursor.execute("SELECT TOP 1 image_path FROM product_images WHERE product_id = ?", (pid,))
            img_row = cursor.fetchone()

        products.append({
            'id': pid, 'title': r[1], 'price': float(r[2]),
            'original_price': float(r[3]) if r[3] else None,
            'condition': r[4], 'location': r[5], 'status': r[6],
            'view_count': r[7], 'created_at': str(r[8]) if r[8] else None,
            'seller_name': r[9], 'seller_credit': r[10],
            'seller_id': r[11],
            'category_id': r[12], 'category_name': r[13],
            'image': img_row[0] if img_row else None
        })

    conn.close()
    return jsonify({'products': products, 'total': total, 'page': page, 'page_size': page_size})


@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.id, p.title, p.price, p.original_price, p.condition, p.description,
               p.location, p.status, p.view_count, p.created_at,
               p.seller_id, u.username, u.credit_score, u.avatar,
               c.id as cat_id, c.name as cat_name
        FROM products p
        JOIN users u ON p.seller_id = u.id
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.id = ?
    """, (product_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': '商品不存在'}), 404

    cursor.execute("UPDATE products SET view_count = view_count + 1 WHERE id = ?", (product_id,))

    cursor.execute("SELECT id, image_path, is_primary FROM product_images WHERE product_id = ? ORDER BY is_primary DESC", (product_id,))
    imgs = [{'id': r[0], 'path': r[1], 'is_primary': r[2]} for r in cursor.fetchall()]

    cursor.execute("""
        SELECT m.id, m.content, m.created_at, u.id as user_id, u.username
        FROM messages m JOIN users u ON m.sender_id = u.id
        WHERE m.product_id = ? ORDER BY m.created_at ASC
    """, (product_id,))
    messages = [{'id': r[0], 'content': r[1], 'created_at': str(r[2]), 'user_id': r[3], 'username': r[4]}
                for r in cursor.fetchall()]

    conn.commit()
    conn.close()

    return jsonify({
        'id': row[0], 'title': row[1], 'price': float(row[2]),
        'original_price': float(row[3]) if row[3] else None,
        'condition': row[4], 'description': row[5], 'location': row[6],
        'status': row[7], 'view_count': row[8], 'created_at': str(row[9]) if row[9] else None,
        'seller_id': row[10], 'seller_name': row[11], 'seller_credit': row[12],
        'seller_avatar': row[13], 'category_id': row[14], 'category_name': row[15],
        'images': imgs, 'messages': messages
    })


@app.route('/api/products', methods=['POST'])
@jwt_required()
def create_product():
    user_id = get_jwt_identity()
    title = request.form.get('title', '').strip()
    category_id = request.form.get('category_id', type=int)
    price = request.form.get('price', type=float)
    original_price = request.form.get('original_price', type=float)
    condition = request.form.get('condition', '')
    description = request.form.get('description', '')
    location = request.form.get('location', '')

    if not title or not price:
        return jsonify({'error': '商品名称和价格不能为空'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO products (seller_id, title, category_id, price, original_price, condition, description, location)
           OUTPUT INSERTED.id VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, title, category_id, price, original_price, condition, description, location)
    )
    product_id = cursor.fetchone()[0]

    files = request.files.getlist('images')
    for i, file in enumerate(files):
        if file and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"p{product_id}_{uuid.uuid4().hex[:8]}.{ext}"
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            cursor.execute(
                "INSERT INTO product_images (product_id, image_path, is_primary) VALUES (?, ?, ?)",
                (product_id, filename, 1 if i == 0 else 0)
            )

    conn.commit()
    conn.close()
    return jsonify({'message': '发布成功', 'product_id': product_id}), 201


@app.route('/api/products/<int:product_id>', methods=['PUT'])
@jwt_required()
def update_product(product_id):
    user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT seller_id FROM products WHERE id = ?", (product_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': '商品不存在'}), 404
    if str(row[0]) != user_id:
        conn.close()
        return jsonify({'error': '无权操作'}), 403

    data = request.get_json()
    cursor.execute("UPDATE products SET title=?, price=?, description=?, location=? WHERE id=?",
                   (data.get('title'), data.get('price'), data.get('description'), data.get('location'), product_id))
    conn.commit()
    conn.close()
    return jsonify({'message': '更新成功'})


@app.route('/api/products/<int:product_id>', methods=['DELETE'])
@jwt_required()
def delete_product(product_id):
    user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT seller_id FROM products WHERE id = ?", (product_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': '商品不存在'}), 404
    if str(row[0]) != user_id:
        cursor.execute("SELECT role FROM users WHERE id = ?", (user_id,))
        role_row = cursor.fetchone()
        if not role_row or role_row[0] not in ('admin', 'super_admin'):
            conn.close()
            return jsonify({'error': '无权操作'}), 403

    cursor.execute("UPDATE products SET status = 'removed' WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': '下架成功'})


@app.route('/api/products/<int:product_id>/favorite', methods=['POST'])
@jwt_required()
def toggle_favorite(product_id):
    user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM favorites WHERE user_id = ? AND product_id = ?", (user_id, product_id))
    existing = cursor.fetchone()
    if existing:
        cursor.execute("DELETE FROM favorites WHERE id = ?", (existing[0],))
        conn.commit()
        conn.close()
        return jsonify({'favorited': False, 'message': '已取消收藏'})
    else:
        cursor.execute("INSERT INTO favorites (user_id, product_id) VALUES (?, ?)", (user_id, product_id))
        conn.commit()
        conn.close()
        return jsonify({'favorited': True, 'message': '已收藏'})


@app.route('/api/products/<int:product_id>/favorite', methods=['GET'])
@jwt_required()
def check_favorite(product_id):
    user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM favorites WHERE user_id = ? AND product_id = ?", (user_id, product_id))
    row = cursor.fetchone()
    conn.close()
    return jsonify({'favorited': row is not None})


@app.route('/api/favorites', methods=['GET'])
@jwt_required()
def get_favorites():
    user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.id, p.title, p.price, p.condition, p.location, p.status, p.created_at,
               u.username, c.name as cat_name
        FROM favorites f
        JOIN products p ON f.product_id = p.id
        JOIN users u ON p.seller_id = u.id
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE f.user_id = ?
        ORDER BY f.created_at DESC
    """, (user_id,))
    rows = cursor.fetchall()
    result = []
    for r in rows:
        cursor.execute("SELECT TOP 1 image_path FROM product_images WHERE product_id = ?", (r[0],))
        img_row = cursor.fetchone()
        result.append({
            'id': r[0], 'title': r[1], 'price': float(r[2]),
            'condition': r[3], 'location': r[4], 'status': r[5],
            'created_at': str(r[6]) if r[6] else None,
            'seller_name': r[7], 'category_name': r[8],
            'image': img_row[0] if img_row else None
        })
    conn.close()
    return jsonify(result)


@app.route('/api/products/<int:product_id>/messages', methods=['POST'])
@jwt_required()
def send_message(product_id):
    user_id = get_jwt_identity()
    data = request.get_json()
    content = data.get('content', '').strip()
    if not content:
        return jsonify({'error': '留言内容不能为空'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM products WHERE id = ?", (product_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'error': '商品不存在'}), 404

    cursor.execute("INSERT INTO messages (product_id, sender_id, content) VALUES (?, ?, ?)",
                   (product_id, user_id, content))
    conn.commit()
    conn.close()
    return jsonify({'message': '留言成功'}), 201


@app.route('/api/products/<int:product_id>/messages', methods=['GET'])
def get_messages(product_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT m.id, m.content, m.created_at, u.id as user_id, u.username
        FROM messages m JOIN users u ON m.sender_id = u.id
        WHERE m.product_id = ? ORDER BY m.created_at ASC
    """, (product_id,))
    rows = cursor.fetchall()
    conn.close()
    return jsonify([{'id': r[0], 'content': r[1], 'created_at': str(r[2]),
                     'user_id': r[3], 'username': r[4]} for r in rows])


@app.route('/api/browse', methods=['POST'])
@jwt_required()
def record_browse():
    user_id = get_jwt_identity()
    data = request.get_json()
    product_id = data.get('product_id')
    if not product_id:
        return jsonify({'error': '商品ID不能为空'}), 400
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO browse_history (user_id, product_id) VALUES (?, ?)", (user_id, product_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'ok'})


@app.route('/api/recommend', methods=['GET'])
@jwt_required()
def get_recommendations():
    user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT p.category_id FROM browse_history bh
        JOIN products p ON bh.product_id = p.id
        WHERE bh.user_id = ? AND p.category_id IS NOT NULL
    """, (user_id,))
    browsed_cats = [r[0] for r in cursor.fetchall()]

    cursor.execute("""
        SELECT DISTINCT p.category_id FROM favorites f
        JOIN products p ON f.product_id = p.id
        WHERE f.user_id = ? AND p.category_id IS NOT NULL
    """, (user_id,))
    fav_cats = [r[0] for r in cursor.fetchall()]

    preferred_cats = list(set(browsed_cats + fav_cats))

    if preferred_cats:
        placeholders = ','.join(['?' for _ in preferred_cats])
        query = f"""SELECT TOP 12 p.id, p.title, p.price, p.condition, p.location, p.created_at,
                    u.username, c.name as cat_name
                    FROM products p
                    JOIN users u ON p.seller_id = u.id
                    LEFT JOIN categories c ON p.category_id = c.id
                    WHERE p.status = 'active' AND p.seller_id != ?
                    AND p.category_id IN ({placeholders})
                    ORDER BY p.view_count DESC, p.created_at DESC"""
        cursor.execute(query, [user_id] + preferred_cats)
    else:
        cursor.execute("""
            SELECT TOP 12 p.id, p.title, p.price, p.condition, p.location, p.created_at,
                   u.username, c.name as cat_name
            FROM products p
            JOIN users u ON p.seller_id = u.id
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.status = 'active' AND p.seller_id != ?
            ORDER BY p.view_count DESC, p.created_at DESC
        """, (user_id,))

    rows = cursor.fetchall()
    result = []
    for r in rows:
        cursor.execute("SELECT TOP 1 image_path FROM product_images WHERE product_id = ?", (r[0],))
        img_row = cursor.fetchone()
        result.append({
            'id': r[0], 'title': r[1], 'price': float(r[2]),
            'condition': r[3], 'location': r[4],
            'created_at': str(r[5]) if r[5] else None,
            'seller_name': r[6], 'category_name': r[7],
            'image': img_row[0] if img_row else None
        })
    conn.close()
    return jsonify(result)


@app.route('/api/ai-classify', methods=['POST'])
def ai_classify():
    keyword_map = {
        '教材': ['教材', '课本', '书', '笔记', '考研', '英语', '数学', '考试', '辅导', 'paper', 'book'],
        '数码': ['手机', '电脑', '平板', '耳机', '充电器', '键盘', '鼠标', '相机', '电子', 'phone', 'laptop'],
        '生活用品': ['台灯', '风扇', '水杯', '椅子', '桌子', '收纳', '洗衣', '镜子', '日用', '生活'],
        '服饰': ['衣服', '鞋', '包', '帽子', '外套', '裤子', '衬衫', '裙子', 'T恤', 'cloth'],
        '运动器材': ['篮球', '足球', '哑铃', '瑜伽', '跑步', '跳绳', '球拍', '运动', '健身', 'sport']
    }

    text = ''
    if request.is_json:
        data = request.get_json()
        text = data.get('title', '') + ' ' + data.get('description', '')
    else:
        text = request.form.get('title', '') + ' ' + request.form.get('description', '')

    text_lower = text.lower()
    scores = {}
    for cat, keywords in keyword_map.items():
        score = sum(1 for kw in keywords if kw.lower() in text_lower)
        scores[cat] = score

    if request.files:
        import random
        random.seed(hash(text) if text else None)
        for cat in scores:
            scores[cat] += random.uniform(0, 1)

    best_cat = max(scores, key=scores.get) if max(scores.values()) > 0 else '生活用品'

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM categories WHERE name = ?", (best_cat,))
    row = cursor.fetchone()
    cat_id = row[0] if row else None
    conn.close()

    return jsonify({
        'category': best_cat,
        'category_id': cat_id,
        'confidence': round(scores[best_cat] / max(sum(scores.values()), 1) * 100, 1),
        'scores': scores
    })


@app.route('/api/orders', methods=['POST'])
@jwt_required()
def create_order():
    buyer_id = get_jwt_identity()
    data = request.get_json()
    product_id = data.get('product_id')

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, seller_id, price, status FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    if not product:
        conn.close()
        return jsonify({'error': '商品不存在'}), 404
    if product[3] != 'active':
        conn.close()
        return jsonify({'error': '商品已下架或已售出'}), 400
    if str(product[1]) == buyer_id:
        conn.close()
        return jsonify({'error': '不能购买自己的商品'}), 400

    cursor.execute(
        "INSERT INTO orders (product_id, buyer_id, seller_id, total_price) OUTPUT INSERTED.id VALUES (?, ?, ?, ?)",
        (product_id, buyer_id, product[1], product[2])
    )
    order_id = cursor.fetchone()[0]
    cursor.execute("UPDATE products SET status = 'reserved' WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': '下单成功', 'order_id': order_id}), 201


@app.route('/api/orders', methods=['GET'])
@jwt_required()
def get_orders():
    user_id = get_jwt_identity()
    role_filter = request.args.get('role', 'buyer')

    conn = get_db_connection()
    cursor = conn.cursor()
    if role_filter == 'seller':
        cursor.execute("""
            SELECT o.id, o.status, o.total_price, o.created_at, o.updated_at,
                   p.id as product_id, p.title, u.username as buyer_name, u.id as buyer_id
            FROM orders o
            JOIN products p ON o.product_id = p.id
            JOIN users u ON o.buyer_id = u.id
            WHERE o.seller_id = ?
            ORDER BY o.created_at DESC
        """, (user_id,))
    else:
        cursor.execute("""
            SELECT o.id, o.status, o.total_price, o.created_at, o.updated_at,
                   p.id as product_id, p.title, u.username as seller_name, u.id as seller_id
            FROM orders o
            JOIN products p ON o.product_id = p.id
            JOIN users u ON o.seller_id = u.id
            WHERE o.buyer_id = ?
            ORDER BY o.created_at DESC
        """, (user_id,))

    rows = cursor.fetchall()
    orders = []
    for r in rows:
        cursor.execute("SELECT TOP 1 image_path FROM product_images WHERE product_id = ?", (r[5],))
        img_row = cursor.fetchone()
        cursor.execute(
            "SELECT rating, content FROM reviews WHERE order_id = ? AND reviewer_id = ?",
            (r[0], user_id)
        )
        my_review_row = cursor.fetchone()
        counterpart_review = None
        if my_review_row:
            cursor.execute(
                "SELECT rating, content FROM reviews WHERE order_id = ? AND reviewer_id = ?",
                (r[0], r[8])
            )
            cr_row = cursor.fetchone()
            if cr_row:
                counterpart_review = {'rating': cr_row[0], 'content': cr_row[1]}
        orders.append({
            'id': r[0], 'status': r[1], 'total_price': float(r[2]),
            'created_at': str(r[3]) if r[3] else None,
            'updated_at': str(r[4]) if r[4] else None,
            'product_id': r[5], 'product_title': r[6],
            'counterpart_name': r[7], 'counterpart_id': r[8],
            'image': img_row[0] if img_row else None,
            'has_reviewed': my_review_row is not None,
            'my_review': {'rating': my_review_row[0], 'content': my_review_row[1]} if my_review_row else None,
            'counterpart_review': counterpart_review
        })
    conn.close()
    return jsonify(orders)


@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
@jwt_required()
def update_order_status(order_id):
    user_id = get_jwt_identity()
    data = request.get_json()
    new_status = data.get('status')

    valid_transitions = {
        'pending': ['confirmed', 'cancelled'],
        'confirmed': ['paid'],
        'paid': ['completed'],
    }

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status, buyer_id, seller_id, product_id FROM orders WHERE id = ?", (order_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': '订单不存在'}), 404

    current_status, buyer_id, seller_id, product_id = row
    buyer_id, seller_id = str(buyer_id), str(seller_id)

    if new_status not in valid_transitions.get(current_status, []):
        conn.close()
        return jsonify({'error': f'不能从 {current_status} 转换到 {new_status}'}), 400

    if new_status == 'cancelled' and user_id not in (buyer_id, seller_id):
        conn.close()
        return jsonify({'error': '无权取消'}), 403
    if new_status == 'confirmed' and user_id != seller_id:
        conn.close()
        return jsonify({'error': '只有卖家可以确认订单'}), 403
    if new_status == 'paid' and user_id != buyer_id:
        conn.close()
        return jsonify({'error': '只有买家可以支付'}), 403

    timestamp = datetime.now()
    cursor.execute("UPDATE orders SET status = ?, updated_at = ? WHERE id = ?",
                   (new_status, timestamp, order_id))

    if new_status == 'completed':
        cursor.execute("UPDATE products SET status = 'sold' WHERE id = ?", (product_id,))
    elif new_status == 'cancelled':
        cursor.execute("UPDATE products SET status = 'active' WHERE id = ?", (product_id,))

    conn.commit()
    conn.close()
    return jsonify({'message': '订单状态已更新'})


@app.route('/api/pay/<int:order_id>', methods=['GET'])
@jwt_required()
def create_payment(order_id):
    user_id = get_jwt_identity()

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT o.id, o.status, o.buyer_id, o.seller_id, o.total_price, p.title "
        "FROM orders o JOIN products p ON o.product_id = p.id WHERE o.id = ?",
        (order_id,)
    )
    row = cursor.fetchone()
    conn.close()

    if not row:
        return jsonify({'error': '订单不存在'}), 404

    order_id_db, status, buyer_id, seller_id, total_price, title = row

    if str(user_id) != str(buyer_id):
        return jsonify({'error': '只有买家可以发起支付'}), 403

    if status != 'confirmed':
        return jsonify({'error': f'订单状态为 {status}，无法支付'}), 400

    out_trade_no = f'SCHOOL_{order_id_db}_{int(time.time())}'
    payment_url = build_payment_url(
        out_trade_no=out_trade_no,
        subject=f'校园二手-{title}',
        total_amount=total_price,
        body=f'订单号: {order_id_db}'
    )

    return jsonify({'payment_url': payment_url})


@app.route('/api/pay/notify', methods=['POST'])
def alipay_notify():
    data = request.form.to_dict()
    print('[Alipay] ===== NOTIFY RECEIVED =====', flush=True)
    print(f'[Alipay] raw form keys: {list(data.keys())}', flush=True)
    params = parse_notify_params(data)
    print(f'[Alipay] parsed params: {json.dumps({k:str(v)[:50] for k,v in params.items()}, ensure_ascii=False)}', flush=True)

    verified = verify_sign(dict(params))
    print(f'[Alipay] verify_sign result: {verified}', flush=True)

    if not verified:
        print('[Alipay] SIGNATURE VERIFICATION FAILED!', flush=True)
        return 'fail', 400

    trade_status = params.get('trade_status', '')
    out_trade_no = params.get('out_trade_no', '')
    print(f'[Alipay] trade_status={trade_status} out_trade_no={out_trade_no}', flush=True)

    if trade_status not in ('TRADE_SUCCESS', 'TRADE_FINISHED'):
        print(f'[Alipay] trade_status not success, returning success (no update)', flush=True)
        return 'success'

    try:
        order_id = int(out_trade_no.split('_')[1])
    except (IndexError, ValueError):
        print('[Alipay] Failed to parse order_id from out_trade_no', flush=True)
        return 'fail', 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM orders WHERE id = ?", (order_id,))
    row = cursor.fetchone()
    if not row or row[0] != 'confirmed':
        print(f'[Alipay] Order {order_id} not in confirmed state (state={row[0] if row else "NOT FOUND"})', flush=True)
        conn.close()
        return 'success'

    timestamp = datetime.now()
    cursor.execute("UPDATE orders SET status = 'paid', updated_at = ? WHERE id = ?",
                   (timestamp, order_id))
    conn.commit()
    conn.close()

    print(f'[Alipay] 订单 {order_id} 支付成功，状态已更新为 paid', flush=True)
    return 'success'


@app.route('/api/pay/return', methods=['GET'])
def alipay_return():
    data = request.args.to_dict()
    params = parse_notify_params(data)

    out_trade_no = params.get('out_trade_no', '')
    try:
        order_id = int(out_trade_no.split('_')[1])
    except (IndexError, ValueError):
        order_id = ''

    total_amount = params.get('total_amount', '')

    if order_id and verify_sign(dict(params)):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM orders WHERE id = ?", (order_id,))
        row = cursor.fetchone()
        if row and row[0] in ('confirmed',):
            timestamp = datetime.now()
            cursor.execute("UPDATE orders SET status = 'paid', updated_at = ? WHERE id = ?",
                           (timestamp, order_id))
            conn.commit()
            print(f'[Alipay-Return] 订单 {order_id} 支付成功，状态已更新为 paid', flush=True)
        conn.close()

    return f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>支付结果</title>
<style>body{{font-family:"Microsoft YaHei";display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;background:#f5f5f7}}
.card{{background:#fff;border-radius:20px;padding:40px;text-align:center;box-shadow:0 4px 24px rgba(0,0,0,.08)}}
h1{{color:#159857}}p{{color:#666;margin:8px 0}}.btn{{display:inline-block;margin-top:20px;padding:10px 28px;background:#159857;color:#fff;border-radius:10px;text-decoration:none}}</style></head>
<body><div class="card"><h1>✅ 支付成功</h1><p>订单号: {escape(str(order_id))}</p><p>金额: ¥{escape(str(total_amount))}</p>
<a class="btn" href="/orders">返回订单页面</a></div></body></html>'''


@app.route('/api/reviews', methods=['POST'])
@jwt_required()
def create_review():
    reviewer_id = get_jwt_identity()
    data = request.get_json()
    order_id = data.get('order_id')
    rating = data.get('rating', 5)
    content = data.get('content', '')

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT buyer_id, seller_id, status FROM orders WHERE id = ?", (order_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': '订单不存在'}), 404

    buyer_id, seller_id, status = row
    buyer_id, seller_id = str(buyer_id), str(seller_id)

    if status != 'completed':
        conn.close()
        return jsonify({'error': '只能评价已完成的订单'}), 400

    if reviewer_id == buyer_id:
        target_id = seller_id
    elif reviewer_id == seller_id:
        target_id = buyer_id
    else:
        conn.close()
        return jsonify({'error': '无权评价'}), 403

    cursor.execute("SELECT id FROM reviews WHERE order_id = ? AND reviewer_id = ?", (order_id, reviewer_id))
    if cursor.fetchone():
        conn.close()
        return jsonify({'error': '已评价过该订单'}), 400

    cursor.execute(
        "INSERT INTO reviews (order_id, reviewer_id, target_user_id, rating, content) VALUES (?, ?, ?, ?, ?)",
        (order_id, reviewer_id, target_id, rating, content)
    )
    cursor.execute("UPDATE users SET credit_score = credit_score + ? WHERE id = ?", (rating, target_id))
    conn.commit()
    conn.close()
    return jsonify({'message': '评价成功'}), 201


@app.route('/api/users/<int:user_id>/reviews', methods=['GET'])
def get_user_reviews(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT r.id, r.rating, r.content, r.created_at, u.username as reviewer_name
        FROM reviews r JOIN users u ON r.reviewer_id = u.id
        WHERE r.target_user_id = ?
        ORDER BY r.created_at DESC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return jsonify([{
        'id': r[0], 'rating': r[1], 'content': r[2],
        'created_at': str(r[3]) if r[3] else None,
        'reviewer_name': r[4]
    } for r in rows])


@app.route('/api/admin/stats', methods=['GET'])
@admin_required
def admin_stats():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM products WHERE status = 'active'")
    total_products = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM orders")
    total_orders = cursor.fetchone()[0]
    cursor.execute("SELECT ISNULL(SUM(total_price), 0) FROM orders WHERE status = 'completed'")
    total_revenue = float(cursor.fetchone()[0])

    cursor.execute("""
        SELECT c.name, COUNT(p.id) as cnt
        FROM categories c LEFT JOIN products p ON c.id = p.category_id AND p.status = 'active'
        GROUP BY c.name ORDER BY cnt DESC
    """)
    category_distribution = [{'name': r[0], 'count': r[1]} for r in cursor.fetchall()]

    cursor.execute("""
        SELECT FORMAT(created_at, 'yyyy-MM') as month, COUNT(*) as cnt
        FROM orders
        WHERE created_at >= DATEADD(MONTH, -6, GETDATE())
        GROUP BY FORMAT(created_at, 'yyyy-MM')
        ORDER BY month
    """)
    order_trend = [{'month': r[0], 'count': r[1]} for r in cursor.fetchall()]

    cursor.execute("""
        SELECT
            SUM(CASE WHEN credit_score < 80 THEN 1 ELSE 0 END) as low,
            SUM(CASE WHEN credit_score >= 80 AND credit_score < 120 THEN 1 ELSE 0 END) as mid,
            SUM(CASE WHEN credit_score >= 120 THEN 1 ELSE 0 END) as high
        FROM users
    """)
    credit_row = cursor.fetchone()
    credit_distribution = [
        {'name': '低信用(<80)', 'count': credit_row[0] or 0},
        {'name': '中等(80-120)', 'count': credit_row[1] or 0},
        {'name': '高信用(>120)', 'count': credit_row[2] or 0},
    ]

    conn.close()
    return jsonify({
        'total_users': total_users,
        'total_products': total_products,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'category_distribution': category_distribution,
        'order_trend': order_trend,
        'credit_distribution': credit_distribution
    })


@app.route('/api/admin/users', methods=['GET'])
@admin_required
def admin_users():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, student_id, phone, email, role, credit_score, is_banned, created_at FROM users ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return jsonify([{
        'id': r[0], 'username': r[1], 'student_id': r[2],
        'phone': r[3], 'email': r[4], 'role': r[5],
        'credit_score': r[6], 'is_banned': bool(r[7]),
        'created_at': str(r[8]) if r[8] else None
    } for r in rows])


@app.route('/api/admin/users/<int:user_id>', methods=['PUT'])
@admin_required
def admin_update_user(user_id):
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    if 'role' in data:
        cursor.execute("UPDATE users SET role = ? WHERE id = ?", (data['role'], user_id))
    if 'credit_score' in data:
        cursor.execute("UPDATE users SET credit_score = ? WHERE id = ?", (data['credit_score'], user_id))
    conn.commit()
    conn.close()
    return jsonify({'message': '更新成功'})


@app.route('/api/admin/orders', methods=['GET'])
@admin_required
def admin_orders():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT o.id, o.status, o.total_price, o.created_at,
               p.title, buyer.username as buyer_name, seller.username as seller_name
        FROM orders o
        JOIN products p ON o.product_id = p.id
        JOIN users buyer ON o.buyer_id = buyer.id
        JOIN users seller ON o.seller_id = seller.id
        ORDER BY o.created_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return jsonify([{
        'id': r[0], 'status': r[1], 'total_price': float(r[2]),
        'created_at': str(r[3]) if r[3] else None,
        'product_title': r[4], 'buyer_name': r[5], 'seller_name': r[6]
    } for r in rows])


@app.route('/api/my-products', methods=['GET'])
@jwt_required()
def my_products():
    user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.id, p.title, p.price, p.status, p.view_count, p.created_at,
               c.name as cat_name, p.location, p.description
        FROM products p LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.seller_id = ? ORDER BY p.created_at DESC
    """, (user_id,))
    rows = cursor.fetchall()
    result = []
    for r in rows:
        cursor.execute("SELECT TOP 1 image_path FROM product_images WHERE product_id = ?", (r[0],))
        img_row = cursor.fetchone()
        result.append({
            'id': r[0], 'title': r[1], 'price': float(r[2]),
            'status': r[3], 'view_count': r[4],
            'created_at': str(r[5]) if r[5] else None,
            'cat_name': r[6],
            'location': r[7] or '',
            'description': r[8] or '',
            'image': img_row[0] if img_row else None
        })
    conn.close()
    return jsonify(result)


@app.route('/api/user/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor()

    username = request.form.get('username', '').strip()
    phone = request.form.get('phone', '').strip()
    email = request.form.get('email', '').strip()
    student_id = request.form.get('student_id', '').strip()
    signature = request.form.get('signature', '').strip()
    gender = request.form.get('gender', '').strip()
    birthday = request.form.get('birthday', '').strip()
    address = request.form.get('address', '').strip()

    if username:
        cursor.execute("SELECT id FROM users WHERE username = ? AND id != ?", (username, user_id))
        if cursor.fetchone():
            conn.close()
            return jsonify({'error': '昵称已被占用'}), 400
        cursor.execute("UPDATE users SET username = ? WHERE id = ?", (username, user_id))

    if phone is not None:
        if phone:
            cursor.execute("SELECT id FROM users WHERE phone = ? AND id != ?", (phone, user_id))
            if cursor.fetchone():
                conn.close()
                return jsonify({'error': '手机号已被其他用户使用'}), 400
        cursor.execute("UPDATE users SET phone = ? WHERE id = ?", (phone or None, user_id))
    if email is not None:
        if email:
            cursor.execute("SELECT id FROM users WHERE email = ? AND id != ?", (email, user_id))
            if cursor.fetchone():
                conn.close()
                return jsonify({'error': '邮箱已被其他用户使用'}), 400
        cursor.execute("UPDATE users SET email = ? WHERE id = ?", (email or None, user_id))
    if student_id is not None:
        if student_id:
            cursor.execute("SELECT id FROM users WHERE student_id = ? AND id != ?", (student_id, user_id))
            if cursor.fetchone():
                conn.close()
                return jsonify({'error': '学号已被其他用户使用'}), 400
        cursor.execute("UPDATE users SET student_id = ? WHERE id = ?", (student_id or None, user_id))
    if signature is not None:
        cursor.execute("UPDATE users SET signature = ? WHERE id = ?", (signature or None, user_id))
    if gender is not None:
        cursor.execute("UPDATE users SET gender = ? WHERE id = ?", (gender or None, user_id))
    if birthday is not None:
        cursor.execute("UPDATE users SET birthday = ? WHERE id = ?", (birthday or None, user_id))
    if address is not None:
        cursor.execute("UPDATE users SET address = ? WHERE id = ?", (address or None, user_id))

    avatar_file = request.files.get('avatar')
    if avatar_file and allowed_file(avatar_file.filename):
        ext = avatar_file.filename.rsplit('.', 1)[1].lower()
        filename = f"avatar_{user_id}_{uuid.uuid4().hex[:8]}.{ext}"
        avatar_file.save(os.path.join(UPLOAD_FOLDER, filename))
        cursor.execute("UPDATE users SET avatar = ? WHERE id = ?", (filename, user_id))

    conn.commit()

    cursor.execute("SELECT id, username, student_id, phone, email, role, credit_score, avatar, signature, gender, birthday, address, created_at FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return jsonify({
        'id': row[0], 'username': row[1], 'student_id': row[2],
        'phone': row[3], 'email': row[4], 'role': row[5],
        'credit_score': row[6], 'avatar': row[7],
        'signature': row[8], 'gender': row[9],
        'birthday': str(row[10]) if row[10] else None,
        'address': row[11],
        'created_at': str(row[12]) if row[12] else None
    })


@app.route('/api/user/change-password', methods=['PUT'])
@jwt_required()
def change_password():
    user_id = get_jwt_identity()
    data = request.get_json()
    old_pw = data.get('old_password', '')
    new_pw = data.get('new_password', '')

    if not old_pw or not new_pw:
        return jsonify({'error': '请填写旧密码和新密码'}), 400
    if len(new_pw) < 6:
        return jsonify({'error': '新密码至少6位'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    if not row or row[0] != hash_password(old_pw):
        conn.close()
        return jsonify({'error': '旧密码错误'}), 400

    cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(new_pw), user_id))
    conn.commit()
    conn.close()
    return jsonify({'message': '密码修改成功'})


@app.route('/api/consultations', methods=['POST'])
@jwt_required()
def create_consultation():
    buyer_id = int(get_jwt_identity())
    data = request.get_json()
    product_id = data.get('product_id')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, seller_id, status FROM products WHERE id = ?", (product_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': '商品不存在'}), 404

    seller_id = row[1]
    if seller_id == buyer_id:
        conn.close()
        return jsonify({'error': '不能咨询自己的商品'}), 400

    cursor.execute(
        "SELECT id FROM consultations WHERE product_id = ? AND buyer_id = ? AND seller_id = ?",
        (product_id, buyer_id, seller_id)
    )
    existing = cursor.fetchone()
    if existing:
        conn.close()
        return jsonify({'consultation_id': existing[0], 'message': '已有咨询记录'}), 200

    cursor.execute(
        "INSERT INTO consultations (product_id, buyer_id, seller_id) OUTPUT INSERTED.id VALUES (?, ?, ?)",
        (product_id, buyer_id, seller_id)
    )
    consultation_id = cursor.fetchone()[0]
    conn.commit()
    conn.close()
    return jsonify({'consultation_id': consultation_id, 'message': '咨询已创建'}), 201


@app.route('/api/consultations/<int:consultation_id>', methods=['GET'])
@jwt_required()
def get_consultation(consultation_id):
    user_id = int(get_jwt_identity())
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT c.id, c.product_id, c.buyer_id, c.seller_id, c.created_at,
                  p.title, p.price, p.status as product_status,
                  bu.username as buyer_name, su.username as seller_name
           FROM consultations c
           JOIN products p ON c.product_id = p.id
           JOIN users bu ON c.buyer_id = bu.id
           JOIN users su ON c.seller_id = su.id
           WHERE c.id = ?""",
        (consultation_id,)
    )
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': '咨询不存在'}), 404

    if user_id not in (row[2], row[3]):
        cursor.execute("SELECT role FROM users WHERE id = ?", (user_id,))
        role_row = cursor.fetchone()
        if not role_row or role_row[0] != 'admin':
            conn.close()
            return jsonify({'error': '无权查看'}), 403

    cursor.execute("SELECT TOP 1 image_path FROM product_images WHERE product_id = ?", (row[1],))
    img_row = cursor.fetchone()

    cursor.execute(
        """SELECT cm.id, cm.content, cm.created_at, cm.sender_id, u.username as sender_name
           FROM consultation_messages cm
           JOIN users u ON cm.sender_id = u.id
           WHERE cm.consultation_id = ?
           ORDER BY cm.created_at ASC""",
        (consultation_id,)
    )
    msgs = [{'id': r[0], 'content': r[1], 'created_at': str(r[2]) if r[2] else None,
             'sender_id': r[3], 'sender_name': r[4]} for r in cursor.fetchall()]

    is_closed = row[6] in ('removed', 'sold')
    conn.close()

    return jsonify({
        'id': row[0], 'product_id': row[1], 'buyer_id': row[2], 'seller_id': row[3],
        'created_at': str(row[4]) if row[4] else None,
        'product_title': row[5], 'product_price': float(row[6]),
        'product_status': row[7],
        'buyer_name': row[8], 'seller_name': row[9],
        'product_image': img_row[0] if img_row else None,
        'is_closed': is_closed,
        'messages': msgs,
        'my_role': 'buyer' if user_id == row[2] else 'seller'
    })


@app.route('/api/consultations/<int:consultation_id>/messages', methods=['POST'])
@jwt_required()
def send_consultation_message(consultation_id):
    user_id = int(get_jwt_identity())
    data = request.get_json()
    content = data.get('content', '').strip()
    if not content:
        return jsonify({'error': '消息不能为空'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT c.id, c.buyer_id, c.seller_id, p.status
           FROM consultations c JOIN products p ON c.product_id = p.id
           WHERE c.id = ?""",
        (consultation_id,)
    )
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': '咨询不存在'}), 404

    if user_id not in (row[1], row[2]):
        conn.close()
        return jsonify({'error': '无权发送消息'}), 403

    if row[3] in ('removed', 'sold'):
        conn.close()
        return jsonify({'error': '商品已关闭，无法发送新消息'}), 400

    cursor.execute(
        "INSERT INTO consultation_messages (consultation_id, sender_id, content) VALUES (?, ?, ?)",
        (consultation_id, user_id, content)
    )
    conn.commit()
    conn.close()
    return jsonify({'message': '发送成功'}), 201


@app.route('/api/user/consultations', methods=['GET'])
@jwt_required()
def get_user_consultations():
    user_id = int(get_jwt_identity())
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT c.id, c.product_id, c.buyer_id, c.seller_id, c.created_at,
                  p.title, p.price,
                  bu.username as buyer_name, su.username as seller_name
           FROM consultations c
           JOIN products p ON c.product_id = p.id
           JOIN users bu ON c.buyer_id = bu.id
           JOIN users su ON c.seller_id = su.id
           WHERE c.buyer_id = ? OR c.seller_id = ?
           ORDER BY c.created_at DESC""",
        (user_id, user_id)
    )
    rows = cursor.fetchall()
    result = []
    for r in rows:
        cursor.execute("SELECT TOP 1 image_path FROM product_images WHERE product_id = ?", (r[1],))
        img_row = cursor.fetchone()
        cursor.execute(
            "SELECT TOP 1 content FROM consultation_messages WHERE consultation_id = ? ORDER BY created_at DESC",
            (r[0],)
        )
        last_msg = cursor.fetchone()
        result.append({
            'id': r[0], 'product_id': r[1], 'buyer_id': r[2], 'seller_id': r[3],
            'created_at': str(r[4]) if r[4] else None,
            'product_title': r[5], 'product_price': float(r[6]),
            'buyer_name': r[7], 'seller_name': r[8],
            'product_image': img_row[0] if img_row else None,
            'my_role': 'buyer' if user_id == r[2] else 'seller',
            'last_message': last_msg[0][:50] if last_msg else None
        })
    conn.close()
    return jsonify(result)


@app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
@admin_required
def admin_delete_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': '用户不存在'}), 404
    if row[0] == 'admin':
        conn.close()
        return jsonify({'error': '不能删除超级管理员'}), 403

    try:
        cursor.execute("DELETE FROM reviews WHERE reviewer_id = ? OR target_user_id = ?", (user_id, user_id))
        cursor.execute("DELETE FROM consultation_messages WHERE sender_id = ?", (user_id,))
        cursor.execute("DELETE FROM browse_history WHERE user_id = ?", (user_id,))
        cursor.execute("DELETE FROM messages WHERE sender_id = ?", (user_id,))
        cursor.execute("DELETE FROM favorites WHERE user_id = ?", (user_id,))

        cursor.execute("DELETE FROM consultations WHERE buyer_id = ? OR seller_id = ?", (user_id, user_id))
        cursor.execute("DELETE FROM orders WHERE buyer_id = ? OR seller_id = ?", (user_id, user_id))

        cursor.execute("DELETE FROM reviews WHERE order_id IN (SELECT id FROM orders WHERE product_id IN (SELECT id FROM products WHERE seller_id = ?))", (user_id,))
        cursor.execute("DELETE FROM consultation_messages WHERE consultation_id IN (SELECT id FROM consultations WHERE product_id IN (SELECT id FROM products WHERE seller_id = ?))", (user_id,))
        cursor.execute("DELETE FROM browse_history WHERE product_id IN (SELECT id FROM products WHERE seller_id = ?)", (user_id,))
        cursor.execute("DELETE FROM messages WHERE product_id IN (SELECT id FROM products WHERE seller_id = ?)", (user_id,))
        cursor.execute("DELETE FROM favorites WHERE product_id IN (SELECT id FROM products WHERE seller_id = ?)", (user_id,))
        cursor.execute("DELETE FROM consultations WHERE product_id IN (SELECT id FROM products WHERE seller_id = ?)", (user_id,))
        cursor.execute("DELETE FROM orders WHERE product_id IN (SELECT id FROM products WHERE seller_id = ?)", (user_id,))
        cursor.execute("DELETE FROM product_images WHERE product_id IN (SELECT id FROM products WHERE seller_id = ?)", (user_id,))
        cursor.execute("DELETE FROM products WHERE seller_id = ?", (user_id,))

        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        return jsonify({'message': '用户已删除'})
    except Exception as e:
        conn.rollback()
        conn.close()
        return jsonify({'error': f'删除失败：{str(e)}'}), 500


@app.route('/api/admin/users/<int:user_id>/ban', methods=['PUT'])
@admin_required
def admin_ban_user(user_id):
    data = request.get_json()
    action = data.get('action', 'ban')

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT username, is_banned FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': '用户不存在'}), 404
    if row[0] == 'admin':
        conn.close()
        return jsonify({'error': '不能封禁超级管理员'}), 403

    new_val = 1 if action == 'ban' else 0
    cursor.execute("UPDATE users SET is_banned = ? WHERE id = ?", (new_val, user_id))
    conn.commit()
    conn.close()
    return jsonify({'message': f'{"已封禁" if action == "ban" else "已解封"}'})


@app.route('/api/admin/products', methods=['GET'])
@admin_required
def admin_products():
    status = request.args.get('status', '')
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """SELECT p.id, p.title, p.price, p.status, p.view_count, p.created_at,
               u.username as seller_name, c.name as cat_name
               FROM products p
               JOIN users u ON p.seller_id = u.id
               LEFT JOIN categories c ON p.category_id = c.id"""
    params = []
    if status:
        query += " WHERE p.status = ?"
        params.append(status)
    query += " ORDER BY p.created_at DESC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    result = []
    for r in rows:
        cursor.execute("SELECT TOP 1 image_path FROM product_images WHERE product_id = ?", (r[0],))
        img_row = cursor.fetchone()
        result.append({
            'id': r[0], 'title': r[1], 'price': float(r[2]),
            'status': r[3], 'view_count': r[4],
            'created_at': str(r[5]) if r[5] else None,
            'seller_name': r[6], 'category_name': r[7],
            'image': img_row[0] if img_row else None
        })
    conn.close()
    return jsonify(result)


@app.route('/api/admin/products/<int:product_id>/violate', methods=['PUT'])
@admin_required
def admin_violate_product(product_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM products WHERE id = ?", (product_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'error': '商品不存在'}), 404
    cursor.execute("UPDATE products SET status = 'removed' WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': '已标记违规并下架'})


if __name__ == '__main__':
    # 默认只监听本机、关闭调试器：debug=True 会开启 Werkzeug 交互式调试控制台，
    # 任何能访问该端口的人都可以在浏览器里执行任意代码，切勿用于公网。
    # 需要时用环境变量打开：
    #   FLASK_DEBUG=1        开启调试（仅本机开发）
    #   FLASK_HOST=0.0.0.0   允许局域网访问
    #   FLASK_PORT=5001      换端口
    app.run(
        debug=os.environ.get('FLASK_DEBUG', '0') == '1',
        host=os.environ.get('FLASK_HOST', '127.0.0.1'),
        port=int(os.environ.get('FLASK_PORT', '5000')),
    )
