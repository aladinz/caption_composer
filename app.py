"""
Caption Composer Web Interface
Local Flask server for the trading intelligence tool
"""

from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
from caption_composer import generate_from_ticker
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure Flask
app.config['JSON_SORT_KEYS'] = False

@app.after_request
def prevent_static_cache(response):
    """Ensure the browser receives updated UI assets after deploys."""
    if response.mimetype in ('text/html', 'text/css', 'text/javascript',
                             'application/javascript'):
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response

@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files (CSS, JS, etc.)"""
    return send_from_directory('.', path)

@app.route('/api/caption/<ticker>')
def get_caption(ticker):
    """
    API endpoint to get trading intelligence for a ticker
    Returns comprehensive market data, analyst ratings, and poetic captions
    """
    try:
        # Validate ticker
        if not ticker or len(ticker) > 10:
            return jsonify({
                'error': 'Invalid ticker symbol',
                'message': 'Please provide a valid ticker symbol (1-10 characters)'
            }), 400
        
        # Generate caption and intelligence
        try:
            account_size = float(request.args.get('account_size', 100000))
            risk_percent = float(request.args.get('risk_percent', 1))
            if account_size <= 0 or risk_percent <= 0:
                raise ValueError
        except (TypeError, ValueError):
            return jsonify({
                'error': 'Invalid sizing parameters',
                'message': 'account_size and risk_percent must be positive numbers'
            }), 400
        try:
            buying_power = request.args.get('buying_power')
            buying_power = float(buying_power) if buying_power is not None else account_size
            min_reward_risk = float(request.args.get('min_reward_risk', 2))
            max_entry_atr = float(request.args.get('max_entry_atr', 1.25))
            if buying_power < 0 or min_reward_risk < 1 or max_entry_atr <= 0:
                raise ValueError
        except (TypeError, ValueError):
            return jsonify({
                'error': 'Invalid planning parameters',
                'message': 'buying_power, min_reward_risk, and max_entry_atr are invalid'
            }), 400
        scoring_weights = None
        weights_param = request.args.get('weights')
        if weights_param:
            try:
                import json
                parsed_weights = json.loads(weights_param)
                if not isinstance(parsed_weights, dict):
                    raise ValueError
                scoring_weights = parsed_weights
            except (TypeError, ValueError, json.JSONDecodeError):
                return jsonify({
                    'error': 'Invalid scoring weights',
                    'message': 'weights must be a JSON object'
                }), 400
        result = generate_from_ticker(
            ticker.upper(),
            account_size=account_size,
            risk_percent=risk_percent,
            scoring_weights=scoring_weights,
            buying_power=buying_power,
            min_reward_risk=min_reward_risk,
            max_entry_atr=max_entry_atr
        )
        
        # Debug log to see what we're sending
        print(f"📅 Earnings date: {result.get('earnings_date')}")
        print(f"📅 Days to earnings: {result.get('days_to_earnings')} (type: {type(result.get('days_to_earnings'))})")
        
        # Return full result
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'error': 'Failed to fetch data',
            'message': str(e),
            'ticker': ticker.upper()
        }), 500

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Falcon Oracle API',
        'version': '2.1'
    })

if __name__ == '__main__':
    print("\n" + "="*80)
    print("🦅 Falcon Oracle 2.1 — Directional Intelligence Upgrade")
    print("="*80)
    print("\n📊 Serving market data with poetic intelligence")
    print("🌐 Access at: http://localhost:5000")
    print("💡 API Endpoint: http://localhost:5000/api/caption/<TICKER>")
    print("\nPress Ctrl+C to stop the server\n")
    
    # Run the Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False,
        use_reloader=False
    )
