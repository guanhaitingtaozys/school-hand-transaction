import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(os.path.dirname(BASE_DIR), 'uploads')

# 可选：读取 .env（把 JWT_SECRET_KEY 等写进 .env 即可，不必改代码）
# 支持两处：web_app/backend/.env（优先）与仓库根目录 .env
# 没有 .env 或没装 python-dotenv 都不会报错
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(BASE_DIR, '.env'))
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(BASE_DIR)), '.env'))
except ImportError:
    pass

# ═══════════════════════════════════════
#  数据库配置
#  TODO 必改：DB_SERVER 换成你自己的 SQL Server 实例名，
#  可填 localhost\SQLEXPRESS、.\SQLEXPRESS 或 你的计算机名\SQLEXPRESS
# ═══════════════════════════════════════
DB_SERVER = r'localhost\SQLEXPRESS'
DB_NAME = 'SchoolHandTransaction'

SQL_SERVER_CONFIG = {
    'driver': '{ODBC Driver 17 for SQL Server}',
    'server': DB_SERVER,
    'database': DB_NAME,
    'trusted_connection': 'yes'
}

# 若使用 SQL Server 账号密码认证，改为下面这种（并删掉上面的 trusted_connection）：
# SQL_SERVER_CONFIG = {
#     'driver': '{ODBC Driver 17 for SQL Server}',
#     'server': DB_SERVER,
#     'database': DB_NAME,
#     'username': 'sa',
#     'password': '你的密码'          # 建议用环境变量读取，不要把口令写进代码
# }

# JWT 密钥：务必换成自己的随机串。留默认值等于把后台钥匙公开挂在门上，
# 任何人都能用它签出一个 admin 的 Token。
#   生成：python -c "import secrets; print(secrets.token_hex(32))"
#   注入：环境变量 JWT_SECRET_KEY，或写进 web_app\backend\.env
JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'please-change-this-jwt-secret')
JWT_ACCESS_TOKEN_EXPIRES = 86400

if JWT_SECRET_KEY == 'please-change-this-jwt-secret':
    import sys
    print('[WARNING] JWT_SECRET_KEY 仍是默认示例值，等于公开了签名密钥；'
          '正式使用前请设置环境变量 JWT_SECRET_KEY', file=sys.stderr)

# OpenWeatherMap 免费 API Key，留空则天气接口返回兜底数据，不影响其他功能
WEATHER_API_KEY = ''
WEATHER_API_URL = 'https://api.openweathermap.org/data/2.5/weather'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ═══════════════════════════════════════
#  支付宝沙箱支付配置
#  不启用支付功能可整段忽略；密钥文件缺失只影响支付，不影响启动
# ═══════════════════════════════════════
# 沙箱 APPID — 在 https://open.alipay.com 沙箱环境中获取
ALIPAY_APP_ID = '你的沙箱APPID'

# 应用私钥路径 (RSA2, 2048位, PKCS#8, 文件内容为纯 Base64)
ALIPAY_PRIVATE_KEY_PATH = os.path.join(BASE_DIR, 'keys', 'app_private_key.txt')

# 支付宝公钥路径 (用于验签回调, 文件内容为纯 Base64)
ALIPAY_PUBLIC_KEY_PATH = os.path.join(BASE_DIR, 'keys', 'alipay_public_key.txt')

# 支付宝网关
ALIPAY_GATEWAY = 'https://openapi-sandbox.dl.alipaydev.com/gateway.do'

# 内网穿透公网地址 (ngrok/frp/cloudflare tunnel)
# 优先读环境变量 NGROK_URL；也可直接改下面的默认值
_DEFAULT_NGROK = 'https://你的固定域名.ngrok-free.dev'
ALIPAY_PUBLIC_BASE = os.environ.get('NGROK_URL', _DEFAULT_NGROK)

if not os.environ.get('NGROK_URL'):
    import sys
    _ngrok_domain = _DEFAULT_NGROK.replace('https://', '').replace('http://', '').rstrip('/')
    print(f'[WARNING] NGROK_URL 未设置，使用默认地址: {_DEFAULT_NGROK}', file=sys.stderr)
    print(f'[WARNING] 请确保 ngrok 已启动: ngrok http --url={_ngrok_domain} 5000', file=sys.stderr)

# 签名算法
ALIPAY_SIGN_TYPE = 'RSA2'

# 字符集
ALIPAY_CHARSET = 'utf-8'

# 说明：本项目直接用 pyodbc 执行 SQL，未引入 SQLAlchemy，
# 因此不提供 SQLALCHEMY_DATABASE_URI；如需 ORM 请自行添加。


def get_alipay_notify_url():
    return f'{ALIPAY_PUBLIC_BASE}/api/pay/notify'


def get_alipay_return_url():
    return f'{ALIPAY_PUBLIC_BASE}/api/pay/return'
