"""
Test script for the Forex Conversion Lambda function.
This can be used for local testing before deployment.
"""

import json
from lambda_function import lambda_handler

def test_currency_conversion():
    """Test successful currency conversion."""
    event = {
        'queryStringParameters': {
            'from': 'USD',
            'to': 'EUR',
            'amount': '100'
        }
    }
    
    context = type('obj', (object,), {'aws_request_id': 'test-request-123'})()
    
    response = lambda_handler(event, context)
    
    print("Test 1: Successful conversion")
    print(f"Status Code: {response['statusCode']}")
    print(f"Response Body: {response['body']}")
    print("-" * 50)

def test_missing_parameters():
    """Test missing parameters error."""
    event = {
        'queryStringParameters': {
            'from': 'USD',
            'amount': '100'
            # Missing 'to' parameter
        }
    }
    
    context = type('obj', (object,), {'aws_request_id': 'test-request-456'})()
    
    response = lambda_handler(event, context)
    
    print("Test 2: Missing parameters")
    print(f"Status Code: {response['statusCode']}")
    print(f"Response Body: {response['body']}")
    print("-" * 50)

def test_invalid_amount():
    """Test invalid amount error."""
    event = {
        'queryStringParameters': {
            'from': 'USD',
            'to': 'EUR',
            'amount': 'invalid'
        }
    }
    
    context = type('obj', (object,), {'aws_request_id': 'test-request-789'})()
    
    response = lambda_handler(event, context)
    
    print("Test 3: Invalid amount")
    print(f"Status Code: {response['statusCode']}")
    print(f"Response Body: {response['body']}")
    print("-" * 50)

def test_same_currency():
    """Test conversion with same currency (should return 1.0 rate)."""
    event = {
        'queryStringParameters': {
            'from': 'USD',
            'to': 'USD',
            'amount': '100'
        }
    }
    
    context = type('obj', (object,), {'aws_request_id': 'test-request-same'})()
    
    response = lambda_handler(event, context)
    
    print("Test 4: Same currency conversion")
    print(f"Status Code: {response['statusCode']}")
    print(f"Response Body: {response['body']}")
    print("-" * 50)

def test_no_query_parameters():
    """Test with no query parameters."""
    event = {
        'queryStringParameters': None
    }
    
    context = type('obj', (object,), {'aws_request_id': 'test-request-none'})()
    
    response = lambda_handler(event, context)
    
    print("Test 5: No query parameters")
    print(f"Status Code: {response['statusCode']}")
    print(f"Response Body: {response['body']}")
    print("-" * 50)

if __name__ == "__main__":
    print("Running Forex Conversion Lambda Tests")
    print("=" * 50)
    
    try:
        test_currency_conversion()
        test_missing_parameters()
        test_invalid_amount()
        test_same_currency()
        test_no_query_parameters()
        
        print("All tests completed!")
        
    except Exception as e:
        print(f"Test failed with error: {str(e)}")
