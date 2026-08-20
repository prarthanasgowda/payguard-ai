import os
import json
import logging
import sys
from flask import Flask, render_template, request, jsonify, redirect, url_for

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import config
from agents.payment_agent import PaymentAgent
from services.history_service import HistoryService
from services.demo_scenarios import DemoScenarioService

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger('PayGuardAI')

app = Flask(__name__)
app.config['SECRET_KEY'] = 'payguard-ai-razorpay-prototype-secret'

# Initialize Agent & Services
agent = PaymentAgent()
history_service = HistoryService()
demo_service = DemoScenarioService()


@app.route('/')
def dashboard():
    """
    Main Analytics Dashboard displaying aggregate synthetic failure investigation stats.
    """
    stats = history_service.get_dashboard_summary()
    recent_investigations = history_service.get_recent_investigations(limit=10)
    scenarios = demo_service.get_all_scenarios()
    return render_template(
        'index.html',
        stats=stats,
        recent=recent_investigations,
        scenarios=scenarios
    )


@app.route('/analyze')
def analyze_page():
    """
    Interactive Payment Investigation Form with pre-fillable demo scenarios.
    """
    scenarios = demo_service.get_all_scenarios()
    return render_template('analyze.html', scenarios=scenarios)


@app.route('/result/<investigation_id>')
def result_page(investigation_id):
    """
    Detailed Investigation Result view displaying failure taxonomy, ML retry probability,
    explainability panel, and next-best-action recommendation card.
    """
    investigation = history_service.get_investigation_by_id(investigation_id)
    if not investigation:
        return render_template('error.html', message=f"Investigation ID '{investigation_id}' not found."), 404
    return render_template('result.html', result=investigation)


@app.route('/history')
def history_page():
    """
    Investigation History Log page.
    """
    items = history_service.get_recent_investigations(limit=100)
    return render_template('history.html', items=items)


@app.route('/model')
def model_page():
    """
    ML Model Insights & Performance Evaluation Dashboard.
    """
    metrics_data = {}
    if os.path.exists(config.METRICS_PATH):
        with open(config.METRICS_PATH, 'r') as f:
            metrics_data = json.load(f)
    return render_template('model.html', metrics=metrics_data)


@app.route('/about')
def about_page():
    """
    Product Story, Architecture, Design Principles, and Responsible AI Disclaimers.
    """
    return render_template('about.html')


# ==========================================
# REST API ENDPOINTS
# ==========================================

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """
    POST /api/analyze
    Main Payment Failure Investigation API Endpoint.
    """
    logger.info("Investigation request received.")
    payload = request.get_json(silent=True) or {}
    
    try:
        result = agent.investigate(payload)
        if result.get('status') == 'SUCCESS':
            history_service.save_investigation(result)
            logger.info(f"Investigation completed successfully: ID={result.get('investigation_id')}")
        else:
            logger.warning(f"Validation failed: {result.get('validation_errors')}")
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Unexpected error during investigation: {e}", exc_info=True)
        return jsonify({
            'status': 'ERROR',
            'message': 'An internal processing error occurred while investigating the payment.',
            'error_details': str(e)
        }), 500


@app.route('/api/history', methods=['GET'])
def api_history():
    """
    GET /api/history
    """
    limit = request.args.get('limit', 50, type=int)
    items = history_service.get_recent_investigations(limit=limit)
    return jsonify({'count': len(items), 'investigations': items})


@app.route('/api/history/<investigation_id>', methods=['GET'])
def api_history_detail(investigation_id):
    """
    GET /api/history/<id>
    """
    inv = history_service.get_investigation_by_id(investigation_id)
    if inv:
        return jsonify(inv)
    return jsonify({'error': 'Investigation not found'}), 404


@app.route('/api/model-metrics', methods=['GET'])
def api_model_metrics():
    """
    GET /api/model-metrics
    """
    if os.path.exists(config.METRICS_PATH):
        with open(config.METRICS_PATH, 'r') as f:
            data = json.load(f)
        return jsonify(data)
    return jsonify({'error': 'Model metrics file not found. Train model first.'}), 404


@app.route('/api/demo-scenarios', methods=['GET'])
def api_demo_scenarios():
    """
    GET /api/demo-scenarios
    """
    return jsonify(demo_service.get_all_scenarios())


@app.errorhandler(404)
def not_found_error(error):
    return render_template('error.html', message="The requested page or endpoint was not found."), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template('error.html', message="An internal server error occurred."), 500


if __name__ == '__main__':
    print("=" * 60)
    print("      PAYGUARD AI - PAYMENT FAILURE INTELLIGENCE AGENT")
    print("      Razorpay AI Builder Internship Prototype")
    print("=" * 60)
    app.run(host='0.0.0.0', port=config.PORT, debug=config.DEBUG)
