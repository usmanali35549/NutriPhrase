import os
os.chdir(r'c:\Users\usman\OneDrive\Desktop\project\v3\nutriphrase')
from app import create_app
app = create_app()
client = app.test_client()
res = client.post('/recommend', json={'journal':'I have eggs and salad, want lose weight'})
print('status', res.status_code)
print('data', res.get_json())
