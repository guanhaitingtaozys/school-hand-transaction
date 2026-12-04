import os
import pyodbc
import hashlib
from config import SQL_SERVER_CONFIG


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def get_db_connection():
    config = SQL_SERVER_CONFIG
    trusted = config.get('trusted_connection', 'no').lower() == 'yes'
    driver = config.get('driver', '{ODBC Driver 17 for SQL Server}')
    conn_attrs = [
        f"DRIVER={{{driver.strip('{}')}}}" if driver.startswith('{') else f"DRIVER={driver}",
        f"SERVER={config['server']}",
        f"DATABASE={config['database']}",
    ]
    if trusted:
        conn_attrs.append("Trusted_Connection=yes")
    else:
        conn_attrs.append(f"UID={config['username']}")
        conn_attrs.append(f"PWD={config['password']}")
    conn_attrs.append("TrustServerCertificate=yes")
    conn_str = ';'.join(conn_attrs) + ';'
    conn = pyodbc.connect(conn_str)
    conn.autocommit = False
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='users' AND xtype='U')
    CREATE TABLE users (
        id INT IDENTITY(1,1) PRIMARY KEY,
        username NVARCHAR(50) NOT NULL,
        student_id NVARCHAR(50),
        phone NVARCHAR(20),
        email NVARCHAR(100),
        password_hash NVARCHAR(256) NOT NULL,
        role NVARCHAR(20) DEFAULT 'user',
        credit_score INT DEFAULT 100,
        is_banned BIT DEFAULT 0,
        avatar NVARCHAR(500),
        signature NVARCHAR(200),
        gender NVARCHAR(10),
        birthday DATE,
        address NVARCHAR(200),
        created_at DATETIME DEFAULT GETDATE()
    )
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'UQ_users_student_id_filtered')
    CREATE UNIQUE INDEX UQ_users_student_id_filtered ON users(student_id) WHERE student_id IS NOT NULL
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'UQ_users_phone_filtered')
    CREATE UNIQUE INDEX UQ_users_phone_filtered ON users(phone) WHERE phone IS NOT NULL
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'UQ_users_email_filtered')
    CREATE UNIQUE INDEX UQ_users_email_filtered ON users(email) WHERE email IS NOT NULL
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='categories' AND xtype='U')
    CREATE TABLE categories (
        id INT IDENTITY(1,1) PRIMARY KEY,
        name NVARCHAR(50) NOT NULL,
        icon NVARCHAR(50)
    )
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='products' AND xtype='U')
    CREATE TABLE products (
        id INT IDENTITY(1,1) PRIMARY KEY,
        seller_id INT NOT NULL,
        title NVARCHAR(200) NOT NULL,
        category_id INT,
        price DECIMAL(10,2) NOT NULL,
        original_price DECIMAL(10,2),
        condition NVARCHAR(20),
        description NVARCHAR(2000),
        location NVARCHAR(200),
        status NVARCHAR(20) DEFAULT 'active',
        view_count INT DEFAULT 0,
        created_at DATETIME DEFAULT GETDATE(),
        FOREIGN KEY (seller_id) REFERENCES users(id),
        FOREIGN KEY (category_id) REFERENCES categories(id)
    )
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='product_images' AND xtype='U')
    CREATE TABLE product_images (
        id INT IDENTITY(1,1) PRIMARY KEY,
        product_id INT NOT NULL,
        image_path NVARCHAR(500) NOT NULL,
        is_primary BIT DEFAULT 0,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
    )
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='favorites' AND xtype='U')
    CREATE TABLE favorites (
        id INT IDENTITY(1,1) PRIMARY KEY,
        user_id INT NOT NULL,
        product_id INT NOT NULL,
        created_at DATETIME DEFAULT GETDATE(),
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (product_id) REFERENCES products(id),
        CONSTRAINT UQ_favorite UNIQUE (user_id, product_id)
    )
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='messages' AND xtype='U')
    CREATE TABLE messages (
        id INT IDENTITY(1,1) PRIMARY KEY,
        product_id INT NOT NULL,
        sender_id INT NOT NULL,
        content NVARCHAR(1000) NOT NULL,
        created_at DATETIME DEFAULT GETDATE(),
        FOREIGN KEY (product_id) REFERENCES products(id),
        FOREIGN KEY (sender_id) REFERENCES users(id)
    )
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='orders' AND xtype='U')
    CREATE TABLE orders (
        id INT IDENTITY(1,1) PRIMARY KEY,
        product_id INT NOT NULL,
        buyer_id INT NOT NULL,
        seller_id INT NOT NULL,
        status NVARCHAR(20) DEFAULT 'pending',
        total_price DECIMAL(10,2) NOT NULL,
        created_at DATETIME DEFAULT GETDATE(),
        updated_at DATETIME DEFAULT GETDATE(),
        FOREIGN KEY (product_id) REFERENCES products(id),
        FOREIGN KEY (buyer_id) REFERENCES users(id),
        FOREIGN KEY (seller_id) REFERENCES users(id)
    )
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='reviews' AND xtype='U')
    CREATE TABLE reviews (
        id INT IDENTITY(1,1) PRIMARY KEY,
        order_id INT NOT NULL,
        reviewer_id INT NOT NULL,
        target_user_id INT NOT NULL,
        rating INT NOT NULL,
        content NVARCHAR(500),
        created_at DATETIME DEFAULT GETDATE(),
        FOREIGN KEY (order_id) REFERENCES orders(id),
        FOREIGN KEY (reviewer_id) REFERENCES users(id),
        FOREIGN KEY (target_user_id) REFERENCES users(id)
    )
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='browse_history' AND xtype='U')
    CREATE TABLE browse_history (
        id INT IDENTITY(1,1) PRIMARY KEY,
        user_id INT NOT NULL,
        product_id INT NOT NULL,
        created_at DATETIME DEFAULT GETDATE(),
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    )
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='consultations' AND xtype='U')
    CREATE TABLE consultations (
        id INT IDENTITY(1,1) PRIMARY KEY,
        product_id INT NOT NULL,
        buyer_id INT NOT NULL,
        seller_id INT NOT NULL,
        created_at DATETIME DEFAULT GETDATE(),
        FOREIGN KEY (product_id) REFERENCES products(id),
        FOREIGN KEY (buyer_id) REFERENCES users(id),
        FOREIGN KEY (seller_id) REFERENCES users(id)
    )
    """)

    cursor.execute("""
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='consultation_messages' AND xtype='U')
    CREATE TABLE consultation_messages (
        id INT IDENTITY(1,1) PRIMARY KEY,
        consultation_id INT NOT NULL,
        sender_id INT NOT NULL,
        content NVARCHAR(2000) NOT NULL,
        created_at DATETIME DEFAULT GETDATE(),
        FOREIGN KEY (consultation_id) REFERENCES consultations(id),
        FOREIGN KEY (sender_id) REFERENCES users(id)
    )
    """)

    categories = ['教材', '数码', '生活用品', '服饰', '运动器材']
    for cat in categories:
        cursor.execute("""
        IF NOT EXISTS (SELECT 1 FROM categories WHERE name = ?)
        INSERT INTO categories (name) VALUES (?)
        """, (cat, cat))

    # 初始管理员口令：可用环境变量 ADMIN_INIT_PASSWORD 覆盖；
    # 未设置时使用课程演示用默认值，登录后请立即在“个人中心”修改
    admin_password = os.environ.get('ADMIN_INIT_PASSWORD', 'admin123')
    cursor.execute("""
    IF NOT EXISTS (SELECT 1 FROM users WHERE username = 'admin')
    INSERT INTO users (username, student_id, password_hash, role, credit_score)
    VALUES ('admin', 'admin001', ?, 'admin', 1000)
    """, (hash_password(admin_password),))

    conn.commit()
    conn.close()
    print("数据库初始化完成！")
    print(f"  管理员账号 admin    初始口令 {admin_password}（首次登录后请立即修改）")


if __name__ == '__main__':
    init_db()
