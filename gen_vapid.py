# Endesha mara moja kwenye kompyuta yako: pip install cryptography && python gen_vapid.py
# Weka matokeo kwenye Vercel Environment Variables. Private key usiishiriki na yeyote.
import base64
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization
b = lambda x: base64.urlsafe_b64encode(x).rstrip(b"=").decode()
k = ec.generate_private_key(ec.SECP256R1())
priv = k.private_numbers().private_value.to_bytes(32, "big")
pub = k.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
print("VAPID_PUBLIC_KEY=" + b(pub))
print("VAPID_PRIVATE_KEY=" + b(priv))
