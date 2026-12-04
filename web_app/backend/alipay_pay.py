import base64
import json
import time
import urllib.parse
from urllib.parse import urlencode, quote_plus

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend

from config import (
    ALIPAY_APP_ID, ALIPAY_GATEWAY, ALIPAY_SIGN_TYPE, ALIPAY_CHARSET,
    ALIPAY_PRIVATE_KEY_PATH, ALIPAY_PUBLIC_KEY_PATH,
    get_alipay_notify_url, get_alipay_return_url
)


def _read_key(path):
    with open(path, 'r') as f:
        return f.read().strip()


def _load_private_key():
    key_pem = _read_key(ALIPAY_PRIVATE_KEY_PATH)
    key_pem = f"-----BEGIN PRIVATE KEY-----\n{key_pem}\n-----END PRIVATE KEY-----"
    return serialization.load_pem_private_key(
        key_pem.encode('utf-8'), password=None, backend=default_backend()
    )


def _load_alipay_public_key():
    key_pem = _read_key(ALIPAY_PUBLIC_KEY_PATH)
    key_pem = f"-----BEGIN PUBLIC KEY-----\n{key_pem}\n-----END PUBLIC KEY-----"
    return serialization.load_pem_public_key(
        key_pem.encode('utf-8'), backend=default_backend()
    )


def sign_params(params):
    sorted_keys = sorted(params.keys())
    sign_content = '&'.join(f'{k}={params[k]}' for k in sorted_keys if params[k] not in (None, ''))

    private_key = _load_private_key()
    signature = private_key.sign(
        sign_content.encode(ALIPAY_CHARSET),
        padding.PKCS1v15(),
        hashes.SHA256()
    )
    return base64.b64encode(signature).decode('utf-8')


def verify_sign(params):
    if 'sign' not in params or 'sign_type' not in params:
        print('[Alipay-verify] missing sign or sign_type', flush=True)
        return False

    received_sign = params.pop('sign')
    sign_type = params.pop('sign_type')

    sorted_keys = sorted(params.keys())
    sign_content = '&'.join(f'{k}={params[k]}' for k in sorted_keys if params[k] not in (None, ''))

    # 不打印 sign_content 原文：其中含买家账号、金额、商品标题等信息，
    # 日志一旦外流等于泄露交易数据，这里只记录字段数量
    print(f'[Alipay-verify] 待验签字段 {len(sorted_keys)} 个', flush=True)

    public_key = _load_alipay_public_key()
    try:
        public_key.verify(
            base64.b64decode(received_sign),
            sign_content.encode(ALIPAY_CHARSET),
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        print('[Alipay-verify] [OK] SIGNATURE VERIFIED OK', flush=True)
        return True
    except Exception as e:
        print(f'[Alipay-verify] [FAIL] VERIFY FAILED: {e}', flush=True)
        return False


def build_payment_url(out_trade_no, subject, total_amount, body=''):
    biz_content = {
        'out_trade_no': out_trade_no,
        'product_code': 'FAST_INSTANT_TRADE_PAY',
        'total_amount': '{:.2f}'.format(total_amount),
        'subject': subject,
        'body': body or subject,
    }

    params = {
        'app_id': ALIPAY_APP_ID,
        'method': 'alipay.trade.page.pay',
        'charset': ALIPAY_CHARSET,
        'sign_type': ALIPAY_SIGN_TYPE,
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'version': '1.0',
        'notify_url': get_alipay_notify_url(),
        'return_url': get_alipay_return_url(),
        'biz_content': json.dumps(biz_content, ensure_ascii=False, separators=(',', ':')),
    }

    params['sign'] = sign_params(params)
    query_string = urlencode(params, quote_via=quote_plus)
    return f'{ALIPAY_GATEWAY}?{query_string}'


def parse_notify_params(data):
    return {k: v[0] if isinstance(v, list) else v for k, v in data.items()}
