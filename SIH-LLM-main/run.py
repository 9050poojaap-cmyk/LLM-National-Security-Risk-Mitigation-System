import os
import sys

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import app

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('data/models', exist_ok=True)
    os.makedirs('data/datasets', exist_ok=True)
    
    print("🚀 Starting LLM Security Risk Mitigation System...")
    print("📊 Dashboard available at: http://localhost:5000")
    print("🔗 API endpoints:")
    print("   - POST /api/detect - Single text detection")
    print("   - POST /api/analyze-batch - Batch analysis")
    print("   - GET /api/network-analysis - Network analysis")
    print("   - GET /api/statistics - Dashboard statistics")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
