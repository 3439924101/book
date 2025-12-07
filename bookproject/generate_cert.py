#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
生成自签名SSL证书（用于本地HTTPS测试）
"""
import os
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from datetime import datetime, timedelta

# 创建ssl目录
ssl_dir = os.path.join(os.path.dirname(__file__), 'ssl')
os.makedirs(ssl_dir, exist_ok=True)

# 生成私钥
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
)

# 创建证书
subject = issuer = x509.Name([
    x509.NameAttribute(NameOID.COUNTRY_NAME, "CN"),
    x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Beijing"),
    x509.NameAttribute(NameOID.LOCALITY_NAME, "Beijing"),
    x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Local Development"),
    x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
])

cert = x509.CertificateBuilder().subject_name(
    subject
).issuer_name(
    issuer
).public_key(
    private_key.public_key()
).serial_number(
    x509.random_serial_number()
).not_valid_before(
    datetime.utcnow()
).not_valid_after(
    datetime.utcnow() + timedelta(days=365)
).add_extension(
    x509.SubjectAlternativeName([
        x509.DNSName("localhost"),
        x509.DNSName("127.0.0.1"),
    ]),
    critical=False,
).sign(private_key, hashes.SHA256())

# 保存私钥
key_path = os.path.join(ssl_dir, 'key.pem')
with open(key_path, 'wb') as f:
    f.write(private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ))

# 保存证书
cert_path = os.path.join(ssl_dir, 'cert.pem')
with open(cert_path, 'wb') as f:
    f.write(cert.public_bytes(serialization.Encoding.PEM))

print(f"✅ 证书生成成功！")
print(f"   私钥: {key_path}")
print(f"   证书: {cert_path}")
print(f"\n⚠️  这是自签名证书，浏览器会显示安全警告，这是正常的。")
print(f"   点击'高级' -> '继续访问'即可。")













