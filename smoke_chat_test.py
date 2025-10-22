import httpx
base='http://127.0.0.1:8000'
# login (OAuth2PasswordRequestForm expects form-encoded data)
r=httpx.post(base+'/api/v1/auth/login', data={'username':'admin@insurance.com','password':'admin12345'})
print('login status', r.status_code, r.text)
if r.status_code!=200:
    raise SystemExit('login failed')
token=r.json().get('access_token')
print('token', token[:30]+'...' if token else None)
headers={'Authorization':f'Bearer {token}'}
# send chat
payload={'content':'Hello, I need help with my policy.'}
r2=httpx.post(base+'/api/v1/chat/send', json=payload, headers=headers, timeout=60)
print('chat status', r2.status_code)
print(r2.text)
