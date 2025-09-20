import requests
import json

def test_api():
    # Test the basic endpoint
    try:
        response = requests.get("http://localhost:8000/")
        print(f"Basic endpoint status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error connecting to basic endpoint: {e}")
    
    # Test the health endpoint
    try:
        response = requests.get("http://localhost:8000/health")
        print(f"\nHealth endpoint status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error connecting to health endpoint: {e}")
    
    # Test the predict endpoint
    try:
        test_data = {
            "text": "COVID-19 vaccines are 95% effective according to clinical trials. Pfizer and Moderna both reported excellent results in their studies.",
            "url": None
        }
        response = requests.post("http://localhost:8000/predict", json=test_data)
        print(f"\nPredict endpoint status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error connecting to predict endpoint: {e}")

if __name__ == "__main__":
    test_api()