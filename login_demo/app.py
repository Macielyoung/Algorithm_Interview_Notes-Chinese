import random
import time
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

# In-memory store for OTPs
# Format: {phone_number: {'code': '123456', 'expires_at': timestamp}}
otp_store = {}
OTP_EXPIRY_SECONDS = 300  # 5 minutes

@app.route('/send_code', methods=['POST'])
def send_code():
    data = request.get_json()
    if not data or 'phone' not in data:
        return jsonify({'error': 'Phone number is required'}), 400

    phone = data['phone']

    # Generate 6-digit code
    code = f"{random.randint(100000, 999999)}"

    # Store code with expiry
    otp_store[phone] = {
        'code': code,
        'expires_at': time.time() + OTP_EXPIRY_SECONDS
    }

    # In a real app, we would send the SMS here via a provider like Twilio/Aliyun.
    # For this demo, we return the code in the response.
    return jsonify({
        'message': 'Verification code sent',
        'code': code  # Exposed for testing purposes
    }), 200

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or 'phone' not in data or 'code' not in data:
        return jsonify({'error': 'Phone and code are required'}), 400

    phone = data['phone']
    code = data['code']

    stored_data = otp_store.get(phone)

    if not stored_data:
        return jsonify({'error': 'No verification code request found for this phone'}), 400

    if time.time() > stored_data['expires_at']:
        del otp_store[phone]
        return jsonify({'error': 'Verification code expired'}), 400

    if stored_data['code'] != code:
        return jsonify({'error': 'Invalid verification code'}), 400

    # Login successful
    # Clear the code after successful use
    del otp_store[phone]

    return jsonify({
        'message': 'Login successful',
        'token': f'mock-token-for-{phone}'
    }), 200

if __name__ == '__main__':
    app.run(debug=True)
