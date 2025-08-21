# mock_server.py - Local server to intercept and modify app responses

from flask import Flask, request, jsonify, make_response
import json
from datetime import datetime

app = Flask(__name__)

# Store requests for analysis
requests_log = []

@app.route('/connect', methods=['POST', 'GET'])
def connect():
    """Handle the /connect endpoint with fake success responses"""
    
    # Log the incoming request
    request_data = {
        'timestamp': datetime.now().isoformat(),
        'method': request.method,
        'headers': dict(request.headers),
        'form_data': dict(request.form) if request.form else None,
        'json_data': request.get_json() if request.is_json else None,
        'raw_data': request.get_data(as_text=True)
    }
    requests_log.append(request_data)
    
    print(f"\n{'='*50}")
    print(f"📱 INTERCEPTED REQUEST at {datetime.now()}")
    print(f"{'='*50}")
    print(f"Method: {request.method}")
    print(f"Headers: {json.dumps(dict(request.headers), indent=2)}")
    
    if request.form:
        print(f"Form Data: {json.dumps(dict(request.form), indent=2)}")
    
    if request.get_json():
        print(f"JSON Data: {json.dumps(request.get_json(), indent=2)}")
        
    print(f"Raw Data: {request.get_data(as_text=True)}")
    print(f"{'='*50}\n")
    
    # Extract some parameters from the original request
    game = request.form.get('game', 'Unknown')
    user_key = request.form.get('user_key', 'Unknown')
    serial = request.form.get('serial', 'Unknown')
    
    # ✅ CREATE SUCCESS RESPONSE BASED ON OBSERVED PATTERN
    # The app seems to return base64 encoded tokens/codes
    # Error: s69t5K1C+chkmpgQqN8PqFxua/tqmX9m2AnmC+31mwSsYbTrVoMMiWj7moAV0q0EdYYs/FP2j5vl+hVkFc4gGg==
    # Expired: s69t5K1C+chkmpgQqN8PqF9gXi6S8NYfPQYVeNYYlDeCJiTuWs8GQmoR81Alz66Z
    # Pattern: s69t5K1C+chkmpgQqN8PqF + different suffix
    
    import base64
    import random
    import string
    
    # Generate fake success codes with same prefix pattern
    base_prefix = "s69t5K1C+chkmpgQqN8PqF"
    
    # Generate different success-like suffixes
    success_formats = [
        # Format 1: Similar length to expired key
        base_prefix + "Abc123SuccessTokenValidUserAuth2024XYZ789",
        
        # Format 2: Similar length to error (longer)
        base_prefix + "ValidAuthTokenSuccess2024UserLoggedInPermGrantedAbcDef123456789XyzWxy",
        
        # Format 3: Custom success pattern
        base_prefix + "LOGIN_SUCCESS_TOKEN_VALID_2024_AUTH_OK",
        
        # Format 4: Try to encode success message
        base_prefix + base64.b64encode(b"SUCCESS_LOGIN_VALID_TOKEN").decode(),
        
        # Format 5: Random but plausible
        base_prefix + ''.join(random.choices(string.ascii_letters + string.digits, k=30))
    ]
    
    # Try format 1 first - change this number to test different formats
    success_code = success_formats[0]  # Change 0 to 1, 2, 3, 4 to test others
    
    # Based on the pattern, the response might be just the code string
    fake_success_response = success_code
    
    print(f"🎯 TRYING SUCCESS CODE: {success_code}")
    print(f"📏 Length: {len(success_code)} characters")
    print(f"🔍 Pattern: Same prefix as error/expired codes")
    
    # Create response - might be plain text, not JSON
    response = make_response(fake_success_response)
    response.headers['Content-Type'] = 'text/plain'  # Try plain text first
    response.headers['Access-Control-Allow-Origin'] = '*'
    
    return response

@app.route('/requests', methods=['GET'])
def view_requests():
    """View all captured requests for analysis"""
    return jsonify({
        "total_requests": len(requests_log),
        "requests": requests_log
    })

@app.route('/debug', methods=['POST'])
def debug_response():
    """Test different response formats to see which one the app accepts"""
    
    test_format = request.args.get('format', '1')
    
    formats = {
        '1': {"status": "ok", "result": "success"},
        '2': {"status": "success", "code": 200, "authenticated": True},
        '3': {"success": True, "login": True},
        '4': {"status": 1, "message": "OK"},
        '5': {"error": False, "data": {"logged_in": True}},
        '6': {}  # Empty response
    }
    
    return jsonify(formats.get(test_format, formats['1']))

@app.route('/analyze', methods=['GET'])
def analyze_responses():
    """Analyze what responses we've sent and app behavior"""
    return """
    <h2>Response Format Testing</h2>
    <p>Try these URLs to test different response formats:</p>
    <ul>
        <li><a href="/debug?format=1">Format 1: Simple status/result</a></li>
        <li><a href="/debug?format=2">Format 2: Status/code/auth</a></li>
        <li><a href="/debug?format=3">Format 3: Boolean success</a></li>
        <li><a href="/debug?format=4">Format 4: Numeric status</a></li>
        <li><a href="/debug?format=5">Format 5: Error false pattern</a></li>
        <li><a href="/debug?format=6">Format 6: Empty response</a></li>
    </ul>
    <p>Change the 'fake_success_response = formatX' in the /connect handler to test each format.</p>
    """

@app.route('/', methods=['GET'])
def home():
    """Home page showing server status"""
    return jsonify({
        "message": "Mock Server is running!",
        "purpose": "Intercept and modify app responses for testing",
        "endpoints": {
            "/connect": "Main app endpoint (POST) - always returns success",
            "/requests": "View captured requests (GET)",
            "/clear": "Clear requests log (POST)"
        },
        "total_requests_captured": len(requests_log),
        "server_time": datetime.now().isoformat()
    })

# Handle any other endpoints the app might call
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def catch_all(path):
    """Catch all other endpoints and return generic success"""
    print(f"📍 Caught request to: /{path}")
    
    return jsonify({
        "status": "success",
        "message": f"Mock response for /{path}",
        "path": path,
        "method": request.method
    })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🎭 MOCK SERVER FOR APP RESPONSE MODIFICATION")
    print("="*60)
    print("Purpose: Bypass authentication by faking success responses")
    print("Target: laragon.androidapp.io")
    print("Port: 8080")
    print("="*60)
    print("\n📋 Next steps:")
    print("1. Find your PC's IP address")
    print("2. Modify phone's hosts file to redirect traffic here")
    print("3. Run your app - it will connect to this server instead")
    print("4. This server will ALWAYS return success responses!")
    print("\n🔥 Starting server...\n")
    
    # Run the server
    app.run(
        host='0.0.0.0',  # Listen on all interfaces
        port=8080,       # Use port 8080 (or change if needed)
        debug=True,      # Enable debug mode for development
        threaded=True    # Handle multiple requests
    )