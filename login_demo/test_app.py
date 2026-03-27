import unittest
import json
from app import app

class LoginTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_send_code(self):
        response = self.app.post('/send_code',
                                 data=json.dumps({'phone': '1234567890'}),
                                 content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('code', data)
        self.assertEqual(len(str(data['code'])), 6)

    def test_login_success(self):
        # First send code
        phone = '1234567890'
        resp_send = self.app.post('/send_code',
                                  data=json.dumps({'phone': phone}),
                                  content_type='application/json')
        code = json.loads(resp_send.data)['code']

        # Then login with that code
        resp_login = self.app.post('/login',
                                   data=json.dumps({'phone': phone, 'code': code}),
                                   content_type='application/json')
        self.assertEqual(resp_login.status_code, 200)
        data = json.loads(resp_login.data)
        self.assertIn('token', data)

    def test_login_fail_wrong_code(self):
        # First send code
        phone = '0987654321'
        self.app.post('/send_code',
                      data=json.dumps({'phone': phone}),
                      content_type='application/json')

        # Try to login with wrong code
        resp_login = self.app.post('/login',
                                   data=json.dumps({'phone': phone, 'code': '000000'}),
                                   content_type='application/json')
        self.assertEqual(resp_login.status_code, 400)
        data = json.loads(resp_login.data)
        self.assertIn('error', data)

    def test_login_fail_no_code_sent(self):
        phone = '5555555555'
        # No code sent for this number
        resp_login = self.app.post('/login',
                                   data=json.dumps({'phone': phone, 'code': '123456'}),
                                   content_type='application/json')
        self.assertEqual(resp_login.status_code, 400)

if __name__ == '__main__':
    unittest.main()
